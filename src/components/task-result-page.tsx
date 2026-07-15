"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { fetchTaskResult } from "@/lib/api-client";
import { buildMockRunResult, CandidateResult, DeepModeProgress, RunResult, StoredSubmission } from "@/lib/mock-run-result";

export function TaskResultPage({ taskId }: { taskId: string }) {
  const [storedSubmission, setStoredSubmission] = useState<StoredSubmission | null>(null);
  const [apiResult, setApiResult] = useState<RunResult | null>(null);
  const [loadState, setLoadState] = useState<"loading" | "ready" | "error">("loading");
  const [error, setError] = useState("");

  useEffect(() => {
    const cachedResult = window.localStorage.getItem(`task_result_${taskId}`);
    if (cachedResult) {
      try {
        setApiResult(JSON.parse(cachedResult) as RunResult);
        setLoadState("ready");
      } catch {
        window.localStorage.removeItem(`task_result_${taskId}`);
      }
    }

    const rawSubmission = window.localStorage.getItem("latest_chat_submission");
    if (rawSubmission) {
      try {
        setStoredSubmission(JSON.parse(rawSubmission) as StoredSubmission);
      } catch {
        setStoredSubmission(null);
      }
    }

    if (isMockPreviewTask(taskId)) {
      setLoadState("ready");
      return;
    }

    fetchTaskResult(taskId)
      .then((result) => {
        setApiResult(result);
        window.localStorage.setItem(`task_result_${taskId}`, JSON.stringify(result));
        setLoadState("ready");
      })
      .catch((loadError) => {
        setError(loadError instanceof Error ? loadError.message : "读取任务结果失败，请确认后端服务已启动。");
        setLoadState("error");
      });
  }, [taskId]);

  const fallbackResult = useMemo(() => buildMockRunResult(taskId, storedSubmission), [taskId, storedSubmission]);
  const result = apiResult || fallbackResult;
  const final = result.finalRecommendation;

  if (loadState === "loading" && !apiResult && !isMockPreviewTask(taskId)) {
    return <ResultState taskId={taskId} title="正在读取任务结果" message="正在从后端获取真实 Agent 运行结果。" />;
  }

  if (loadState === "error" && !apiResult && !isMockPreviewTask(taskId)) {
    return <ResultState taskId={taskId} title="读取任务结果失败" message={error} />;
  }

  return (
    <main className="page-shell">
      <div className="app-frame">
        <aside className="sidebar">
          <div className="brand">
            <span className="brand-mark">AI</span>
            <span>Strategy Game Agent</span>
          </div>

          <div className="sidebar-section">
            <p className="sidebar-title">任务 ID</p>
            <div className="mode-pill">
              <span>{result.taskId}</span>
              <strong>{result.status === "completed" ? "完成" : "处理中"}</strong>
            </div>
          </div>

          <div className="sidebar-section">
            <p className="sidebar-title">MVP 页面</p>
            <div className="mode-pill">
              <span>任务结果</span>
              <strong>当前</strong>
            </div>
            <Link className="sidebar-link" href="/history">
              历史任务
            </Link>
          </div>
        </aside>

        <section className="main result-main">
          <header className="main-header">
            <div>
              <h1 className="main-title">任务结果</h1>
              <p className="main-subtitle">
                {result.platform} · {result.mode} · {result.userProfileLabel}
              </p>
            </div>
            <span className="status-chip">最终推荐：{final.versionId}</span>
          </header>

          <section className="result-summary" aria-label="最终推荐版本">
            <div>
              <p className="section-kicker">最终推荐版本</p>
              <h2 className="result-title">{final.title}</h2>
              <p className="result-reason">{final.recommendationReason}</p>
            </div>
            <ScorePanel candidate={final} />
          </section>

          <ScoreVisualization candidates={result.candidates} deepModeProgress={result.deepModeProgress} />

          {result.deepModeProgress ? <DeepModeStatus progress={result.deepModeProgress} /> : null}

          <section className="result-section" aria-label="完整内容">
            <div className="section-heading">
              <p className="section-kicker">完整内容</p>
              <span className={`risk-badge risk-${final.riskLevel}`}>{final.riskLevel}</span>
            </div>
            <ContentOutput candidate={final} />
          </section>

          <section className="result-section" aria-label="候选版本对比">
            <div className="section-heading">
              <p className="section-kicker">备选版本对比</p>
              <span className="muted-text">至少三个候选版本</span>
            </div>
            <div className="candidate-grid">
              {result.candidates.map((candidate) => (
                <article className="candidate-card" key={candidate.versionId}>
                  <div className="candidate-head">
                    <span className="rank-label">#{candidate.rank}</span>
                    <span className={`risk-badge risk-${candidate.riskLevel}`}>{candidate.riskLevel}</span>
                  </div>
                  <h3>{candidate.title}</h3>
                  <p>{candidate.recommendationReason}</p>
                  <div className="tag-row">
                    {candidate.strategyTags.map((tag) => (
                      <span className="strategy-tag" key={tag}>
                        {tag}
                      </span>
                    ))}
                  </div>
                  <ScorePanel candidate={candidate} compact />
                </article>
              ))}
            </div>
          </section>
        </section>
      </div>
    </main>
  );
}

function isMockPreviewTask(taskId: string) {
  return taskId === "local-preview" || taskId.startsWith("sample-");
}

function ResultState({ taskId, title, message }: { taskId: string; title: string; message: string }) {
  return (
    <main className="page-shell">
      <div className="app-frame">
        <aside className="sidebar">
          <div className="brand">
            <span className="brand-mark">AI</span>
            <span>Strategy Game Agent</span>
          </div>
          <div className="sidebar-section">
            <p className="sidebar-title">任务 ID</p>
            <div className="mode-pill">
              <span>{taskId}</span>
              <strong>读取中</strong>
            </div>
          </div>
        </aside>
        <section className="main">
          <header className="main-header">
            <div>
              <h1 className="main-title">{title}</h1>
              <p className="main-subtitle">{message}</p>
            </div>
            <Link className="secondary-link" href="/">
              返回新建
            </Link>
          </header>
        </section>
      </div>
    </main>
  );
}

function ScoreVisualization({
  candidates,
  deepModeProgress
}: {
  candidates: CandidateResult[];
  deepModeProgress?: DeepModeProgress;
}) {
  const recommendedCandidate = candidates.find((candidate) => candidate.rank === 1);

  if (!recommendedCandidate?.scores) {
    return (
      <section className="result-section" aria-label="评分可视化">
        <p className="section-kicker">评分可视化</p>
        <div className="empty-state">暂无评分数据，完成 Agent 评估后将在这里展示三方评分对比。</div>
      </section>
    );
  }

  const agentRows = [
    ["Creator", recommendedCandidate.scores.creator, "内容吸引力"],
    ["User", recommendedCandidate.scores.user, "用户匹配"],
    ["Platform", recommendedCandidate.scores.platform, "平台推荐"]
  ] as const;

  return (
    <section className="result-section" aria-label="评分可视化">
      <div className="section-heading">
        <p className="section-kicker">评分可视化</p>
        <span className="muted-text">轻量三 Agent 对比</span>
      </div>

      <div className="score-visual-grid">
        <div className="agent-compare" aria-label="三 Agent 评分对比">
          {agentRows.map(([agent, score, description]) => (
            <div className="agent-score-card" key={agent}>
              <span>{agent}</span>
              <strong>{score}</strong>
              <p>{description}</p>
              <div className="score-track" aria-hidden="true">
                <span style={{ width: `${score}%` }} />
              </div>
            </div>
          ))}
        </div>

        <div className="score-table" aria-label="候选版本评分矩阵">
          <div className="score-table-row score-table-head">
            <span>版本</span>
            <span>Creator</span>
            <span>User</span>
            <span>Platform</span>
            <span>综合分</span>
          </div>
          {candidates.map((candidate) => (
            <div className="score-table-row" key={candidate.versionId}>
              <span>{candidate.versionId}</span>
              <span>{candidate.scores.creator}</span>
              <span>{candidate.scores.user}</span>
              <span>{candidate.scores.platform}</span>
              <strong>{candidate.scores.overall}</strong>
            </div>
          ))}
        </div>
      </div>

      {deepModeProgress ? (
        <div className="round-score-table" aria-label="深度模式轮次综合分">
          <div className="score-table-row score-table-head">
            <span>轮次</span>
            <span>最高分版本</span>
            <span>综合分</span>
            <span>状态</span>
          </div>
          {deepModeProgress.rounds.map((round) => (
            <div className="score-table-row" key={round.roundNumber}>
              <span>第 {round.roundNumber} 轮</span>
              <span>{round.topCandidateId}</span>
              <strong>{round.overallScore}</strong>
              <span>{round.statusLabel}</span>
            </div>
          ))}
        </div>
      ) : null}
    </section>
  );
}

function DeepModeStatus({ progress }: { progress: DeepModeProgress }) {
  const completionPercent = Math.round((progress.currentRound / progress.maxRounds) * 100);

  return (
    <section className="result-section" aria-label="深度模式状态">
      <div className="section-heading">
        <p className="section-kicker">深度模式状态</p>
        <span className={`status-dot status-${progress.executionStatus}`}>{progress.executionStatusLabel}</span>
      </div>

      <div className="deep-status-panel">
        <div className="deep-status-overview">
          <div>
            <span className="muted-text">当前轮次</span>
            <strong>
              {progress.currentRound} / {progress.maxRounds}
            </strong>
          </div>
          <div>
            <span className="muted-text">最终收敛状态</span>
            <strong>{progress.convergenceStatus}</strong>
          </div>
          <p>{progress.convergenceReason}</p>
        </div>

        <div className="deep-progress-track" aria-label="深度模式执行进度">
          <span style={{ width: `${completionPercent}%` }} />
        </div>

        <div className="round-grid" aria-label="轮次进度">
          {progress.rounds.map((round) => (
            <article className="round-item" key={round.roundNumber}>
              <div className="candidate-head">
                <span className="rank-label">第 {round.roundNumber} 轮</span>
                <span className={`status-dot status-${round.status}`}>{round.statusLabel}</span>
              </div>
              <strong>{round.topCandidateId}</strong>
              <p>{round.summary}</p>
              <span className="muted-text">综合分 {round.overallScore}</span>
            </article>
          ))}
        </div>

        <div className="strategy-path" aria-label="策略路径">
          <p className="section-kicker">策略路径</p>
          <ol>
            {progress.strategyPath.map((step) => (
              <li key={step}>{step}</li>
            ))}
          </ol>
        </div>
      </div>
    </section>
  );
}

function ScorePanel({ candidate, compact = false }: { candidate: CandidateResult; compact?: boolean }) {
  const rows = [
    ["Creator", candidate.scores.creator],
    ["User", candidate.scores.user],
    ["Platform", candidate.scores.platform],
    ["综合分", candidate.scores.overall]
  ] as const;

  return (
    <div className={compact ? "score-panel score-panel-compact" : "score-panel"} aria-label="Agent 评分">
      {rows.map(([label, score]) => (
        <div className="score-row" key={label}>
          <span>{label}</span>
          <div className="score-track" aria-hidden="true">
            <span style={{ width: `${score}%` }} />
          </div>
          <strong>{score}</strong>
        </div>
      ))}
    </div>
  );
}

function ContentOutput({ candidate }: { candidate: CandidateResult }) {
  const fields = [
    ["标题", candidate.title],
    ["正文", candidate.body],
    ["话题标签", candidate.topicTags.join(" ")],
    ["封面建议", candidate.coverSuggestion],
    ["策略标签", candidate.strategyTags.join("、")],
    ["修改理由", candidate.revisionReason],
    ["风险提示", candidate.riskWarning],
    ["发布建议", candidate.publishingSuggestion]
  ] as const;

  return (
    <div className="content-output">
      {fields.map(([label, value]) => (
        <div className="output-field" key={label}>
          <p>{label}</p>
          <span>{value}</span>
        </div>
      ))}
    </div>
  );
}
