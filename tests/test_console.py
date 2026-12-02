# @author: YuZhangWang
# @date: 2026-11-10 04:36:48
# @link: https://yuzhang.wang/

from HelloUv.Console import MakeConsole


def test_console_uses_modern_windows_rendering():
    Console = MakeConsole()

    assert Console.legacy_windows is False
