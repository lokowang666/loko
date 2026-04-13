"""
fetcher.py — 从 nba_api 获取比赛数据
"""
from datetime import datetime
import time
import logging

from nba_api.stats.endpoints import (
    scoreboardv2,
    leaguestandingsv3,
    boxscoretraditionalv2,
)

logger = logging.getLogger(__name__)

# NBA API 限速：每次请求之间等待 0.6 秒
_DELAY = 0.6


def _rows_to_dicts(result_set) -> list[dict]:
    """将 nba_api ResultSet 转为 list[dict]。"""
    data = result_set.get_dict()
    headers = data["headers"]
    return [dict(zip(headers, row)) for row in data["data"]]


def fetch_games(date: datetime) -> tuple[list[dict], list[dict]]:
    """
    获取指定日期的比赛列表和比分。

    返回: (game_headers, line_scores)
      game_headers — 每场比赛的元信息（GAME_ID、GAME_SEQUENCE 等）
      line_scores  — 每队的得分详情（TEAM_ABBREVIATION、PTS 等）
    """
    date_str = date.strftime("%m/%d/%Y")
    logger.info("获取 %s 的比赛数据...", date_str)
    time.sleep(_DELAY)

    board = scoreboardv2.ScoreboardV2(game_date=date_str, timeout=30)
    game_headers = _rows_to_dicts(board.game_header)
    line_scores = _rows_to_dicts(board.line_score)
    return game_headers, line_scores


def fetch_box_score(game_id: str) -> list[dict]:
    """
    获取单场比赛的球员数据（得分、篮板、助攻等）。
    """
    logger.info("获取比赛 %s 球员数据...", game_id)
    time.sleep(_DELAY)

    box = boxscoretraditionalv2.BoxScoreTraditionalV2(game_id=game_id, timeout=30)
    return _rows_to_dicts(box.player_stats)


def fetch_standings() -> list[dict]:
    """
    获取当前联盟积分榜。
    """
    logger.info("获取联盟积分榜...")
    time.sleep(_DELAY)

    standings = leaguestandingsv3.LeagueStandingsV3(timeout=30)
    return _rows_to_dicts(standings.standings)
