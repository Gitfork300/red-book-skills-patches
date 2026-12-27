"""本地敏感值读取（skill 包内零敏感字面量）。

真实端口/路径/昵称只存工作区 `_skill_local.json`（不随 skill 分发）。
读取优先级：环境变量 > 本地配置文件 > 明确报错（不硬编码兜底，避免敏感值回流 skill）。

环境变量：
  XHS_SKILL_LOCAL_CONFIG  本地配置 JSON 路径（默认 <workspace>/_skill_local.json）
  XHS_WORKSPACE           业务工作区路径（默认 C:/xhs）
  XHS_CDP_PORT_PUBLISH    发布实例端口（覆盖配置）
  XHS_CDP_PORT_COMMENT    评论实例端口（覆盖配置）
  XHS_NICKNAME            我方账号昵称（覆盖配置）
"""

import json
import os

_ENV_CONFIG = "XHS_SKILL_LOCAL_CONFIG"
_ENV_WORKSPACE = "XHS_WORKSPACE"
_ENV_PUB = "XHS_CDP_PORT_PUBLISH"
_ENV_COM = "XHS_CDP_PORT_COMMENT"
_ENV_NICK = "XHS_NICKNAME"
_DEFAULTS = {}  # 无任何硬编码敏感值；缺失即报错


def config_path():
    """本地配置路径：环境变量 > <workspace>/_skill_local.json。"""
    p = os.environ.get(_ENV_CONFIG)
    if p:
        return p
    ws = os.environ.get(_ENV_WORKSPACE) or os.path.join("C:" + os.sep, "xhs")
    return os.path.join(ws, "xhs_publish", "_skill_local.json")


def load():
    """读本地配置（每次重读，避免运行期改配置不生效）。缺失即报错。"""
    p = config_path()
    if not os.path.isfile(p):
        raise RuntimeError(
            "缺少本地敏感值配置：%s。请在业务工作区建立 _skill_local.json "
            "（含 port_publish / port_comment / nickname / profile_dirs），"
            "或设置 %s 指向它。" % (p, _ENV_CONFIG)
        )
    with open(p, encoding="utf-8") as fh:
        data = json.load(fh)
    return data


def _get(key, env_name, cast=None):
    v = os.environ.get(env_name)
    if v is None:
        v = load().get(key)
    if v is None:
        raise RuntimeError("本地配置缺少 %s，且未设置 %s" % (key, env_name))
    return cast(v) if cast else v


def port_publish():
    return _get("port_publish", _ENV_PUB, int)


def port_comment():
    return _get("port_comment", _ENV_COM, int)


def nickname():
    return _get("nickname", _ENV_NICK, str)


def profile_dir(which):
    dirs = load().get("profile_dirs", {})
    if which not in dirs:
        raise RuntimeError("本地配置 profile_dirs 缺少 %s" % which)
    return dirs[which]


if __name__ == "__main__":
    print("config:", config_path())
    print("port_publish:", port_publish())
    print("port_comment:", port_comment())
    print("nickname:", nickname())
