from backend.app.schemas import PlatformName, UserInput, UserProfileType
from backend.app.services.task_parser import TaskParser


def test_complete_task_input_preserves_user_specified_content() -> None:
    user_input = UserInput(
        content_goal="优化 AI 副业小红书内容",
        platform=PlatformName.xiaohongshu,
        user_profile=UserProfileType.rational,
        existing_content="原始正文内容",
        optimization_goal="提高点击率但避免标题党",
        constraints=["不要承诺固定收益"],
    )

    parsed = TaskParser().parse("请帮我优化 AI 副业内容，面向上班族", user_input=user_input)

    assert parsed.content_goal == "优化 AI 副业小红书内容"
    assert parsed.platform == PlatformName.xiaohongshu
    assert parsed.user_profile == UserProfileType.rational
    assert parsed.profile_source == "user_specified"
    assert parsed.existing_content == "原始正文内容"
    assert parsed.constraints == ["不要承诺固定收益"]


def test_single_sentence_input_infers_platform_topic_and_profile() -> None:
    parsed = TaskParser().parse("帮我优化一篇关于 AI 副业的小红书内容，提高点击率但不要太标题党")

    assert parsed.platform == PlatformName.xiaohongshu
    assert parsed.topic == "AI副业"
    assert parsed.user_profile == UserProfileType.benefit_oriented
    assert parsed.profile_source == "system_inferred"
    assert "避免标题党" in parsed.constraints
    assert parsed.optimization_goal == "提高点击率"


def test_user_specified_profile_is_not_overwritten_by_auto_detection() -> None:
    user_input = UserInput(
        content_goal="优化小红书涨粉内容",
        user_profile=UserProfileType.emotional,
    )

    parsed = TaskParser().parse("这是一篇面向理性分析型职场人的小红书涨粉内容", user_input=user_input)

    assert parsed.user_profile == UserProfileType.emotional
    assert parsed.profile_source == "user_specified"
    assert parsed.target_audience == "情绪驱动型用户"


def test_fixed_auto_detection_samples_infer_expected_audience() -> None:
    parser = TaskParser()

    ai_side_hustle = parser.parse("零基础小白想做 AI 副业，小红书内容怎么写")
    office_worker = parser.parse("给职场上班族看的下班副业小红书笔记")
    creator = parser.parse("低经验内容创作者想做小红书运营涨粉")

    assert ai_side_hustle.target_audience == "AI 副业新手"
    assert office_worker.target_audience == "职场人"
    assert creator.target_audience == "低经验内容创作者"


def test_single_line_structured_input_extracts_clean_goal_and_topic() -> None:
    raw_input = "平台：小红书 内容目标：帮我优化一篇健身减脂小红书内容，目标用户是上班族，希望提高收藏 用户画像：auto 执行模式：默认单轮"

    parsed = TaskParser().parse(raw_input)

    assert parsed.content_goal == "优化一篇健身减脂小红书内容，目标用户是上班族，希望提高收藏"
    assert parsed.topic == "健身减脂"
    assert "平台：" not in parsed.topic
    assert "内容目标：" not in parsed.topic


def test_free_form_input_extracts_topic_audience_and_requirements() -> None:
    raw_input = "写一篇小红书推广儿童护眼灯，目标用户是宝妈，要求口语化，不要营销感，必须提到护眼认证，提高评论互动"

    parsed = TaskParser().parse(raw_input)

    assert parsed.topic == "儿童护眼灯"
    assert parsed.target_audience == "宝妈"
    assert "口语化表达" in parsed.constraints
    assert "降低营销感" in parsed.constraints
    assert "增强互动引导" in parsed.constraints
    assert any("必须提到护眼认证" in constraint for constraint in parsed.constraints)
    assert parsed.optimization_goal == "提高互动率"
