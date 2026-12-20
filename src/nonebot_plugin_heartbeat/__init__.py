from typing import Annotated

from nonebot import get_bot, get_plugin_config, on_command, require
from nonebot.adapters.onebot.v11 import Bot, PrivateMessageEvent
from nonebot.plugin import PluginMetadata
from pydantic import BaseModel, Field

require("nonebot_plugin_apscheduler")

from apscheduler.triggers.interval import IntervalTrigger
from nonebot_plugin_apscheduler import scheduler


class Config(BaseModel):
    target: Annotated[int, Field(description="发送目标QQ号，单聊")]
    msg: Annotated[str, Field(description="要发送的消息")] = "pong"
    interval: Annotated[int, Field(description="心跳间隔秒数")] = 3600
    target_ping_only: Annotated[
        bool, Field(description="是否只允许target使用`/ping`命令")
    ] = True


__plugin_meta__ = PluginMetadata(
    name="nonebot-plugin-heartbeat",
    description="定时向指定账号发送心跳消息，以便及时发现账号掉线",
    usage="",
    config=Config,
    supported_adapters={"~onebot.v11"},
)

config = get_plugin_config(Config)
ping_cmd = on_command("ping")


@scheduler.scheduled_job(IntervalTrigger(seconds=config.interval))
async def _():
    bot = get_bot()
    if not isinstance(bot, Bot):
        raise TypeError("仅支持onebot v11适配器")
    await bot.send_private_msg(user_id=config.target, message=config.msg)


@ping_cmd.handle()
async def _(event: PrivateMessageEvent):
    if event.user_id != config.target:
        await ping_cmd.finish()
    await ping_cmd.finish(config.msg)
