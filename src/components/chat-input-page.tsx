"use client";

import { FormEvent, useMemo, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { createTask } from "@/lib/api-client";

type RunMode = "single_round" | "deep";
type UserProfile = "auto" | "rational" | "benefit_oriented" | "emotional" | "trend_following";

type SubmissionPayload = {
  platform: "xiaohongshu";
  contentGoal: string;
  existingContent: string;
  userProfile: UserProfile;
  constraints: string[];
  mode: RunMode;
};

const profileOptions: Array<{ value: UserProfile; label: string }> = [
  { value: "auto", label: "系统自动检测" },
  { value: "rational", label: "理性分析型" },
  { value: "benefit_oriented", label: "利益导向型" },
  { value: "emotional", label: "情绪驱动型" },
  { value: "trend_following", label: "跟风型" }
];

export function ChatInputPage() {
  const router = useRouter();
  const [contentGoal, setContentGoal] = useState("");
  const [existingContent, setExistingContent] = useState("");
  const [userProfile, setUserProfile] = useState<UserProfile>("auto");
  const [constraintsText, setConstraintsText] = useState("真实、实用、避免承诺具体收益");
  const [mode, setMode] = useState<RunMode>("single_round");
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submittedPayload, setSubmittedPayload] = useState<SubmissionPayload | null>(null);

  const constraints = useMemo(
    () =>
      constraintsText
        .split(/[，,、\n]/)
        .map((item) => item.trim())
        .filter(Boolean),
    [constraintsText]
  );

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmedGoal = contentGoal.trim();

    if (!trimmedGoal) {
      setError("请输入内容目标，至少写一句你想优化的内容方向。");
      return;
    }

    const payload: SubmissionPayload = {
      platform: "xiaohongshu",
      contentGoal: trimmedGoal,
      existingContent: existingContent.trim(),
      userProfile,
      constraints,
      mode
    };

    window.localStorage.setItem("latest_chat_submission", JSON.stringify(payload));
    setSubmittedPayload(payload);
    setError("");
    setIsSubmitting(true);

    try {
      const result = await createTask(payload);
      window.localStorage.setItem(`task_result_${result.taskId}`, JSON.stringify(result));
      router.push(`/runs/${result.taskId}`);
    } catch (createError) {
      setError(createError instanceof Error ? createError.message : "创建任务失败，请确认后端服务已启动。");
    } finally {
      setIsSubmitting(false);
    }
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
            <p className="sidebar-title">平台</p>
            <div className="platform-pill">
              <span>小红书</span>
              <strong>默认</strong>
            </div>
          </div>

          <div className="sidebar-section">
            <p className="sidebar-title">MVP 页面</p>
            <div className="mode-pill">
              <span>Chat 输入</span>
              <strong>当前</strong>
            </div>
            <Link className="sidebar-link" href="/history">
              历史任务
            </Link>
          </div>
        </aside>

        <section className="main">
          <header className="main-header">
            <div>
              <h1 className="main-title">小红书内容策略优化</h1>
              <p className="main-subtitle">
                输入内容目标、已有文案、用户画像和约束条件，系统会按 Creator / User / Platform
                三方闭环生成结构化任务。
              </p>
            </div>
            <span className="status-chip">默认平台：小红书</span>
          </header>

          <div className="chat-grid">
            <form className="panel form-grid" onSubmit={handleSubmit}>
              <label className="field">
                <span className="label-row">
                  <span>内容目标</span>
                  <span>必填</span>
                </span>
                <textarea
                  className="textarea"
                  value={contentGoal}
                  onChange={(event) => setContentGoal(event.target.value)}
                  placeholder="例如：帮我写一篇小红书内容，主题是用 AI 做副业，新手也能看懂。"
                />
              </label>

              <label className="field">
                <span className="label-row">
                  <span>已有文案</span>
                  <span>可选</span>
                </span>
                <textarea
                  className="textarea"
                  value={existingContent}
                  onChange={(event) => setExistingContent(event.target.value)}
                  placeholder="粘贴已有标题、开头、正文或草稿。没有可以留空。"
                />
              </label>

              <label className="field">
                <span className="label-row">
                  <span>用户画像</span>
                  <span>可自动检测</span>
                </span>
                <select
                  className="select"
                  value={userProfile}
                  onChange={(event) => setUserProfile(event.target.value as UserProfile)}
                >
                  {profileOptions.map((option) => (
                    <option key={option.value} value={option.value}>
                      {option.label}
                    </option>
                  ))}
                </select>
              </label>

              <label className="field">
                <span className="label-row">
                  <span>约束条件</span>
                  <span>用逗号或换行分隔</span>
                </span>
                <input
                  className="input"
                  value={constraintsText}
                  onChange={(event) => setConstraintsText(event.target.value)}
                  placeholder="真实、实用、避免承诺具体收益"
                />
              </label>

              <div className="field">
                <span className="label-row">
                  <span>执行模式</span>
                  <span>深度模式最多三轮</span>
                </span>
                <div className="segmented" role="group" aria-label="执行模式">
                  <button
                    type="button"
                    className={mode === "single_round" ? "segment segment-active" : "segment"}
                    onClick={() => setMode("single_round")}
                  >
                    默认单轮
                  </button>
                  <button
                    type="button"
                    className={mode === "deep" ? "segment segment-active" : "segment"}
                    onClick={() => setMode("deep")}
                  >
                    深度模式
                  </button>
                </div>
              </div>

              <div className="submit-row">
                {error ? <span className="error-text">{error}</span> : <span className="error-text" />}
                <button className="primary-button" type="submit" disabled={isSubmitting}>
                  {isSubmitting ? "正在运行 Agent..." : "创建优化任务"}
                </button>
              </div>
            </form>

            <section className="panel preview" aria-label="任务预览">
              <div className="notice">
                提交后会调用后端 workflow 创建真实任务，并进入任务结果页查看三 Agent 评分和推荐内容。
              </div>
              <PreviewBlock label="平台" value="小红书" />
              <PreviewBlock label="执行模式" value={mode === "single_round" ? "默认单轮" : "深度模式"} />
              <PreviewBlock
                label="用户画像"
                value={profileOptions.find((option) => option.value === userProfile)?.label ?? "系统自动检测"}
              />
              <PreviewBlock label="约束条件" value={constraints.length ? constraints.join("\n") : "未填写"} />
              <PreviewBlock
                label="最近一次提交"
                value={submittedPayload ? JSON.stringify(submittedPayload, null, 2) : "尚未提交"}
              />
            </section>
          </div>
        </section>
      </div>
    </main>
  );
}

function PreviewBlock({ label, value }: { label: string; value: string }) {
  return (
    <div className="preview-block">
      <p className="preview-label">{label}</p>
      <p className="preview-value">{value}</p>
    </div>
  );
}
