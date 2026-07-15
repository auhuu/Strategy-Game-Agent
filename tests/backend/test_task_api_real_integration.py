from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def test_create_single_round_task_runs_workflow_and_returns_real_result() -> None:
    response = client.post(
        "/tasks",
        json={
            "content_goal": "帮我优化 AI 副业小红书内容，适合新手，不要标题党",
            "platform": "xiaohongshu",
            "user_profile": "auto",
            "constraints": ["真实", "实用", "避免承诺具体收益"],
            "mode": "single_round",
        },
    )

    assert response.status_code == 200
    payload = response.json()

    assert payload["taskId"] != "local-preview"
    assert payload["mode"] == "默认单轮"
    assert payload["platform"] == "小红书"
    assert payload["contentGoal"]
    assert payload["finalRecommendation"]["versionId"]
    assert len(payload["candidates"]) >= 3
    assert all(candidate["scores"]["overall"] <= 100 for candidate in payload["candidates"])

    detail_response = client.get(f"/tasks/{payload['taskId']}")

    assert detail_response.status_code == 200
    detail_payload = detail_response.json()
    assert detail_payload["taskId"] == payload["taskId"]
    assert detail_payload["finalRecommendation"]["title"]


def test_create_deep_task_returns_round_progress_and_history_entry() -> None:
    response = client.post(
        "/tasks",
        json={
            "content_goal": "深度优化 AI 副业小红书内容，需要多轮策略变化",
            "platform": "xiaohongshu",
            "user_profile": "benefit_oriented",
            "constraints": ["提高收藏", "不能夸大收益"],
            "mode": "deep",
        },
    )

    assert response.status_code == 200
    payload = response.json()

    assert payload["mode"] == "深度模式"
    assert payload["deepModeProgress"]["maxRounds"] == 3
    assert len(payload["deepModeProgress"]["rounds"]) == 3
    assert payload["deepModeProgress"]["strategyPath"]

    history_response = client.get("/tasks")

    assert history_response.status_code == 200
    history = history_response.json()
    assert any(task["taskId"] == payload["taskId"] for task in history)


def test_create_task_with_fitness_goal_does_not_reuse_fixed_template(monkeypatch) -> None:
    monkeypatch.setenv("LLM_MOCK_ENABLED", "true")

    response = client.post(
        "/tasks",
        json={
            "content_goal": "帮我优化一篇健身减脂小红书内容，目标用户是上班族，希望提高收藏",
            "platform": "xiaohongshu",
            "user_profile": "auto",
            "constraints": ["真实", "实用", "避免身材焦虑"],
            "mode": "single_round",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    titles = [candidate["title"] for candidate in payload["candidates"]]

    assert payload["contentGoal"] == "帮我优化一篇健身减脂小红书内容，目标用户是上班族，希望提高收藏"
    assert all("适不适合你？用这份清单先自查" not in title for title in titles)
    assert all("平台：" not in title and "内容目标：" not in title for title in titles)
    assert len(set(titles)) == 3
    assert "健身减脂" in payload["finalRecommendation"]["title"]
