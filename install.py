"""管理全局规则和旧版迁移。技能由 npx skills add 安装。"""
import argparse
import fcntl
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RULES = {"codex": ".codex/AGENTS.md", "claude": ".claude/CLAUDE.md",
         "orca": ".orca/bots/bot/SOUL.md"}
SKILLS = ("design-principles", "project-goals", "empirical-research", "verification")
LEGACY = {f".{a}/skills/wl-{s}/{file}": f".{a}/skills/{s}/{file}"
          for a in ("agents", "claude", "workbuddy", "codebuddy") for s in SKILLS
          for file in (["SKILL.md", "references/ttlflow.md"] if s == "verification" else ["SKILL.md"])}
START, END = "<!-- agent-workflow:start -->", "<!-- agent-workflow:end -->"
STATE = ".agent-workflow/installed.json"


def check(ok, why):
    if not ok:
        raise ValueError(why)


def source(key):
    p = ROOT / key
    check(p.resolve() == p and p.is_file(), "模板路径异常：" + key)
    text = p.read_text(encoding="utf-8")
    check(text.strip(), "空模板：" + key)
    return text.strip()


def target(home, key):
    p = home / key
    check(p.resolve() == p and not p.is_symlink(), "不替换链接：" + key)
    return p


def read(home, key):
    p = target(home, key)
    if not p.exists():
        return None
    check(p.is_file() and p.stat().st_nlink == 1, "拒绝特殊文件或硬链接：" + key)
    return p.read_bytes().decode()


def render(agent, old, previous):
    key = RULES[agent]
    old = old or ""
    adapter = source(agent + "/" + Path(key).name)
    body = [source("shared/principles.md"), source("shared/routing.md")]
    if agent == "orca":
        check(old.startswith("# 开发总控") and old.count("\n## 授权记录\n") == 1,
              "未识别开发总控，请先单独核对 Orca 的 Bot 目录及授权记录")
        body.append(adapter)
    else:
        body += [source("shared/engineering.md"), adapter]
    block = START + "\n" + "\n\n".join(body) + "\n" + END
    if previous is not None:
        check(isinstance(previous, str) and previous.startswith(START) and previous.endswith(END)
              and old.count(START) == old.count(END) == 1 and previous in old,
              "受管段被修改，先合并：" + key)
        return old.replace(previous, block, 1), block
    check(START not in old and END not in old, "有未知受管段：" + key)
    if agent == "orca":
        marker = "\n## 授权记录\n"
        return old.replace(marker, "\n" + block + "\n" + marker), block
    title = "# Codex 工程协作" if agent == "codex" else "# Claude Code 工程协作"
    # 仅迁移已经逐条纳入共享模板的旧版；陌生规则不能被重排或丢弃。
    suffix = []
    for line in old.splitlines():
        if line.startswith("@"):
            suffix.append(line)
        elif line.strip() and line != title:
            lines = line.replace("。下属派工遵循", "。\n下属派工遵循").splitlines()
            check(all(v in block.splitlines() for v in lines),
                  "旧规则含未纳入模板的内容，已停止，请先人工合并：" + key)
    return "\n\n".join([title, block, *suffix]) + "\n", block


def plan(home, agents):
    raw = read(home, STATE)
    prior = json.loads(raw) if raw is not None else {}
    check(isinstance(prior, dict), "安装状态格式错误")
    owned = prior.copy()
    changes = {}

    for agent in agents:
        if agent in RULES:
            key = RULES[agent]
            before = read(home, key)
            value, owned[key] = render(agent, before, prior.get(key))
            if value != before:
                changes[key] = [before, value]
    # 迁移时保留未选入口依赖的旧技能。只收回上一版有记录且未被修改的文件。
    if not any("wl-" + s in owned.get(key, "") for s in SKILLS for key in RULES.values()):
        for key, new_key in LEGACY.items():
            if key not in prior:
                continue
            current = read(home, key)
            if current is not None:
                check(current == prior[key], "旧技能有手改，先合并：" + key)
                skill_path = new_key.split("/skills/", 1)[1]
                dest = home / new_key
                canonical = target(home, ".agents/skills/" + skill_path)
                check(dest.is_file() and dest.resolve() == canonical and
                      dest.read_bytes() == (ROOT / "skills" / skill_path).read_bytes(),
                      "先用 npx skills 安装并核对共享链接：" + new_key)
                changes[key] = [current, None]
            del owned[key]
    if prior != owned:
        changes[STATE] = [raw, json.dumps(owned, ensure_ascii=False, sort_keys=True, indent=2) + "\n"]
    return changes


def write(home, key, before, after):
    p = target(home, key)
    check(read(home, key) == before, "文件已变：" + key)
    if after is None:
        check(before is not None, "不删除未知文件")
        p.unlink()
        return
    p.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=p.parent, delete=False) as f:
        tmp = Path(f.name)
    try:
        if before is not None:
            # macOS cp -p 保留已有文件权限、ACL 与扩展属性。
            subprocess.run(["/bin/cp", "-p", str(p), str(tmp)], check=True)
        with tmp.open("wb") as out:
            out.write(after.encode())
            out.flush()
            os.fsync(out.fileno())
        if before is None:
            os.link(tmp, p)
        else:
            check(read(home, key) == before, "文件已变：" + key)
            tmp.replace(p)
    finally:
        tmp.unlink(missing_ok=True)


def apply(home, changes):
    if not changes:
        return
    for key, (old, _) in changes.items():
        check(read(home, key) == old, "预览后已变化：" + key)
    folder = target(home, ".agent-workflow/backups")
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    backup = folder / (datetime.now().strftime("%Y%m%d-%H%M%S-%f") + ".json")
    with backup.open("x", encoding="utf-8") as out:
        json.dump(changes, out, ensure_ascii=False)
        out.flush()
        os.fsync(out.fileno())
    print("本机备份：", backup)
    done = []
    try:
        for key, (old, new) in changes.items():
            write(home, key, old, new)
            done.append(key)
        for key, (_, new) in changes.items():
            check(read(home, key) == new, "回读不一致：" + key)
    except (Exception, KeyboardInterrupt):
        for key in reversed(done):
            old, new = changes[key]
            try:
                if read(home, key) == new:
                    write(home, key, new, old)
            except (OSError, ValueError, subprocess.SubprocessError) as err:
                print("请按备份核对：", key, err, file=sys.stderr)
        raise


def restore(home, name):
    check(Path(name).name == name and name.endswith(".json"), "只接受本机备份文件名")
    saved = json.loads(read(home, ".agent-workflow/backups/" + name) or "null")
    valid = {STATE, *RULES.values(), *LEGACY}
    check(isinstance(saved, dict) and saved.keys() <= valid, "备份范围不符")
    changes = {}
    for key, (old, new) in saved.items():
        check(all(x is None or isinstance(x, str) for x in (old, new)), "备份格式错误")
        current = read(home, key)
        if current == old:
            continue
        check(current == new, "安装后已变，停止恢复：" + key)
        changes[key] = [new, old]
    return changes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("agents", nargs="*", help="codex claude orca；技能用 npx skills add")
    parser.add_argument("--apply", action="store_true", help="写入；不加只预览")
    parser.add_argument("--restore", metavar="备份文件名")
    args = parser.parse_args()
    home = Path.home().resolve()
    agents = args.agents or ["codex", "claude"]
    check(set(agents) <= set(RULES), "规则仅支持 codex claude orca；技能请用 npx skills add")
    check(not (args.restore and args.agents), "恢复不接受 Agent 参数")
    os.umask(0o077)
    if args.apply:
        folder = target(home, ".agent-workflow")
        folder.mkdir(mode=0o700, exist_ok=True)
        lock = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    changes = restore(home, args.restore) if args.restore else plan(home, agents)
    for key in changes:
        print(key)
    if args.apply:
        apply(home, changes)
        print("已回读核对。" if changes else "无变更。")
    else:
        print("仅预览；变更文件数：", len(changes))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
