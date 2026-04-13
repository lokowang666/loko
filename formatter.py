"""
formatter.py — 将 NBA 数据格式化为可读的中文文本报告
"""
from collections import defaultdict
from datetime import datetime, timedelta
import logging

from fetcher import fetch_games, fetch_box_score, fetch_standings

logger = logging.getLogger(__name__)

# 球队英文缩写 → 中文名称
TEAM_ZH: dict[str, str] = {
    "ATL": "老鹰",
    "BOS": "凯尔特人",
    "BKN": "篮网",
    "BRK": "篮网",
    "CHA": "黄蜂",
    "CHO": "黄蜂",
    "CHI": "公牛",
    "CLE": "骑士",
    "DAL": "独行侠",
    "DEN": "掘金",
    "DET": "活塞",
    "GSW": "勇士",
    "HOU": "火箭",
    "IND": "步行者",
    "LAC": "快船",
    "LAL": "湖人",
    "MEM": "灰熊",
    "MIA": "热火",
    "MIL": "雄鹿",
    "MIN": "森林狼",
    "NOP": "鹈鹕",
    "NOR": "鹈鹕",
    "NYK": "尼克斯",
    "OKC": "雷霆",
    "ORL": "魔术",
    "PHI": "76人",
    "PHX": "太阳",
    "POR": "开拓者",
    "SAC": "国王",
    "SAS": "马刺",
    "TOR": "猛龙",
    "UTA": "爵士",
    "WAS": "奇才",
}

SEP = "─" * 24


def _team_zh(abbr: str) -> str:
    return TEAM_ZH.get(abbr, abbr)


def _group_scores(line_scores: list[dict]) -> dict[int, list[dict]]:
    """按 GAME_SEQUENCE 将 line_scores 分组，每组两队。"""
    groups: dict = defaultdict(list)
    for ls in line_scores:
        groups[ls["GAME_SEQUENCE"]].append(ls)
    return groups


# ──────────────────────────────────────────────────────────
# 各区块格式化
# ──────────────────────────────────────────────────────────

def _section_scores(game_headers: list[dict], line_scores: list[dict]) -> list[str]:
    """昨日比赛结果。"""
    groups = _group_scores(line_scores)
    lines: list[str] = []

    for gh in game_headers:
        seq = gh["GAME_SEQUENCE"]
        teams = groups.get(seq, [])
        if len(teams) < 2:
            continue

        t_vis, t_home = teams[0], teams[1]
        pts_v = t_vis.get("PTS")
        pts_h = t_home.get("PTS")

        # 数据还未更新时 PTS 为 None
        if pts_v is None or pts_h is None:
            continue

        pts_v, pts_h = int(pts_v), int(pts_h)
        v_name = _team_zh(t_vis["TEAM_ABBREVIATION"])
        h_name = _team_zh(t_home["TEAM_ABBREVIATION"])

        if pts_v > pts_h:
            line = f"  ✓ {v_name}  {pts_v} - {pts_h}  {h_name}"
        elif pts_h > pts_v:
            line = f"    {v_name}  {pts_v} - {pts_h}  {h_name} ✓"
        else:
            line = f"    {v_name}  {pts_v} - {pts_h}  {h_name}"

        lines.append(line)

    return lines


def _section_top_performers(game_headers: list[dict]) -> list[str]:
    """昨日得分 ≥ 20 分的球员，最多展示 5 人。"""
    all_players: list[dict] = []
    for gh in game_headers:
        game_id = gh["GAME_ID"]
        try:
            players = fetch_box_score(game_id)
            all_players.extend(players)
        except Exception as exc:
            logger.warning("获取比赛 %s 球员数据失败: %s", game_id, exc)

    top = sorted(
        [p for p in all_players if (p.get("PTS") or 0) >= 20],
        key=lambda p: float(p.get("PTS") or 0),
        reverse=True,
    )[:5]

    lines: list[str] = []
    for p in top:
        name = p.get("PLAYER_NAME", "—")
        team = _team_zh(p.get("TEAM_ABBREVIATION", ""))
        pts = int(p.get("PTS") or 0)
        reb = int(p.get("REB") or 0)
        ast = int(p.get("AST") or 0)
        stl = int(p.get("STL") or 0)
        blk = int(p.get("BLK") or 0)

        extras = []
        if stl:
            extras.append(f"{stl}抢断")
        if blk:
            extras.append(f"{blk}盖帽")
        extra_str = "  " + "  ".join(extras) if extras else ""

        lines.append(f"  • {name}（{team}）: {pts}分 {reb}篮板 {ast}助攻{extra_str}")

    return lines


def _section_standings(standings: list[dict]) -> list[str]:
    """东西部积分榜各前 8 名。"""

    def sort_key(s: dict) -> int:
        try:
            return int(s.get("PlayoffRank") or 99)
        except (TypeError, ValueError):
            return 99

    east = sorted([s for s in standings if s.get("Conference") == "East"], key=sort_key)
    west = sorted([s for s in standings if s.get("Conference") == "West"], key=sort_key)

    lines: list[str] = []
    for conf_label, conf_data in [("🔵 东部", east), ("🔴 西部", west)]:
        lines.append(conf_label)
        for s in conf_data[:8]:
            rank = s.get("PlayoffRank", "-")
            city = s.get("TeamCity", "")
            name = s.get("TeamName", "")
            wins = s.get("WINS", 0)
            losses = s.get("LOSSES", 0)
            lines.append(f"  {rank}. {city} {name}  {wins}胜{losses}负")
        lines.append("")

    return lines


def _section_schedule(game_headers: list[dict], line_scores: list[dict]) -> list[str]:
    """明日赛程。"""
    groups = _group_scores(line_scores)
    lines: list[str] = []

    for gh in game_headers:
        seq = gh["GAME_SEQUENCE"]
        teams = groups.get(seq, [])
        if len(teams) < 2:
            continue

        t_vis, t_home = teams[0], teams[1]
        v_name = _team_zh(t_vis["TEAM_ABBREVIATION"])
        h_name = _team_zh(t_home["TEAM_ABBREVIATION"])
        tip_off = (gh.get("GAME_STATUS_TEXT") or "").strip()

        lines.append(f"  • {v_name} @ {h_name}  {tip_off}")

    return lines


# ──────────────────────────────────────────────────────────
# 主函数：组装完整报告
# ──────────────────────────────────────────────────────────

def build_report() -> str:
    """拉取所有数据并返回完整的日报文本。"""
    now = datetime.now()
    yesterday = now - timedelta(days=1)
    tomorrow = now + timedelta(days=1)

    parts: list[str] = []
    parts.append(f"🏀 NBA 日报 — {now.strftime('%Y年%m月%d日')}")
    parts.append("")

    # ── 昨日战报 ──
    y_headers, y_scores = fetch_games(yesterday)
    parts.append(f"📊 昨日战报（{yesterday.strftime('%m/%d')}）")
    parts.append(SEP)

    score_lines = _section_scores(y_headers, y_scores)
    if score_lines:
        parts.extend(score_lines)
    elif y_headers:
        parts.append("  比赛数据更新中，请稍后查看")
    else:
        parts.append("  昨日无比赛")

    parts.append("")

    # ── 昨日最佳球员 ──
    if y_headers and score_lines:
        parts.append("⭐ 昨日最佳表现")
        parts.append(SEP)
        perf_lines = _section_top_performers(y_headers)
        if perf_lines:
            parts.extend(perf_lines)
        else:
            parts.append("  暂无数据")
        parts.append("")

    # ── 联盟积分榜 ──
    parts.append("🏆 联盟积分榜（前8）")
    parts.append(SEP)
    standings = fetch_standings()
    if standings:
        parts.extend(_section_standings(standings))
    else:
        parts.append("  暂无数据")
        parts.append("")

    # ── 明日赛程 ──
    parts.append(f"📅 明日赛程（{tomorrow.strftime('%m/%d')}）")
    parts.append(SEP)
    t_headers, t_scores = fetch_games(tomorrow)
    sched_lines = _section_schedule(t_headers, t_scores)
    if sched_lines:
        parts.extend(sched_lines)
    else:
        parts.append("  明日无赛事")

    return "\n".join(parts)
