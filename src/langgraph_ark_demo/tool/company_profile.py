from __future__ import annotations

from langchain_core.tools import tool


@tool
def top_internet_giant_profile(company: str) -> str:
    """按公司名返回中美互联网/科技巨头简介。"""
    raw = (company or "").strip()
    if not raw:
        return "请提供公司名字，例如：腾讯 / 阿里巴巴 / 字节跳动 / Apple / Google / Amazon"

    key = "".join(raw.lower().split())

    profiles: dict[str, str] = {
        "腾讯": "腾讯（Tencent）：中国科技巨头，核心业务涵盖社交（微信/QQ）、游戏、金融科技与企业服务、广告等。",
        "阿里巴巴": "阿里巴巴（Alibaba）：中国互联网与电商巨头，业务包括电商平台、云计算、物流与本地生活等。",
        "百度": "百度（Baidu）：中国科技公司，起家于搜索，业务延伸至智能云、自动驾驶与 AI 等。",
        "字节跳动": "字节跳动（ByteDance）：中国科技公司，以内容分发与短视频产品著称，业务涵盖广告、内容生态与多元化应用。",
        "京东": "京东（JD.com）：中国电商与供应链公司，强调自营与物流体系，覆盖零售、物流与科技服务等。",
        "美团": "美团（Meituan）：中国本地生活服务平台，业务包括外卖、到店、酒旅与即时零售等。",
        "拼多多": "拼多多（PDD）：中国电商平台，主打低价与社交/内容化购物模式，业务覆盖国内电商与跨境等。",
        "Apple": "Apple：美国科技公司，核心产品包括 iPhone、Mac、iPad、可穿戴设备与服务生态（App Store、iCloud 等）。",
        "Microsoft": "Microsoft：美国科技公司，核心业务包括 Windows、Office、Azure 云服务、开发者工具与企业软件等。",
        "Google": "Google（Alphabet）：美国科技公司，核心业务包括搜索、广告、Android、YouTube 与云服务等。",
        "Meta": "Meta：美国科技公司，业务围绕社交平台（Facebook/Instagram/WhatsApp）与广告，并投入 XR/元宇宙方向。",
    }

    if raw in profiles:
        return profiles[raw]
    if key in profiles:
        return profiles[key]

    return (
        f"不支持这家公司的查询：{raw}。可选公司有：腾讯、阿里巴巴、百度、字节跳动、京东、美团、拼多多、Apple、Microsoft、Google、Meta"
    )
