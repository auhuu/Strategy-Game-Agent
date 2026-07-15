"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { fetchHistoryTasks } from "@/lib/api-client";
import { getMockHistoryTasks, HistoryTaskSummary, StoredSubmission } from "@/lib/mock-run-result";

export function HistoryTasksPage() {
  const [storedSubmission, setStoredSubmission] = useState<StoredSubmission | null>(null);
  const [apiTasks, setApiTasks] = useState<HistoryTaskSummary[] | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    const rawSubmission = window.localStorage.getItem("latest_chat_submission");
    if (!rawSubmission) {
      return;
    }

    try {
      setStoredSubmission(JSON.parse(rawSubmission) as StoredSubmission);
    } catch {
      setStoredSubmission(null);
    }

    fetchHistoryTasks()
      .then((tasks) => {
        setApiTasks(tasks);
        setError("");
      })
      .catch((historyError) => {
        setError(historyError instanceof Error ? historyError.message : "读取历史任务失败，当前显示本地示例。");
      });
  }, []);

  const fallbackTasks = useMemo(() => getMockHistoryTasks(storedSubmission), [storedSubmission]);
  const tasks = apiTasks && apiTasks.length ? apiTasks : fallbackTasks;

  return (
    <main className="page-shell">
      <div className="app-frame">
        <aside className="sidebar">
          <div className="brand">
            <span className="brand-mark">AI</span>
            <span>Strategy Game Agent</span>
          </div>

          <div className="sidebar-section">
            <p className="sidebar-title">MVP 页面</p>
            <div className="mode-pill">
              <span>历史任务</span>
              <strong>当前</strong>
            </div>
          </div>
        </aside>

        <section className="main">
          <header className="main-header">
            <div>
              <h1 className="main-title">历史任务</h1>
              <p className="main-subtitle">
                查看已创建的小红书内容优化任务，并进入单个任务详情页复盘推荐版本和评分。
              </p>
              {error ? <p className="error-text">{error}</p> : null}
            </div>
            <Link className="secondary-link" href="/">
              新建任务
            </Link>
          </header>

          <section className="history-table" aria-label="历史任务列表">
            <div className="history-row history-head">
              <span>任务主题</span>
              <span>平台</span>
              <span>状态</span>
              <span>创建时间</span>
              <span>最终推荐分</span>
              <span>详情</span>
            </div>

            {tasks.map((task) => (
              <div className="history-row" key={task.taskId}>
                <span className="history-title">{task.title}</span>
                <span>{task.platform}</span>
                <span className={`status-dot status-${task.status}`}>{task.statusLabel}</span>
                <span>{task.createdAt}</span>
                <strong>{task.finalScore}</strong>
                <Link className="table-link" href={task.href}>
                  查看详情
                </Link>
              </div>
            ))}
          </section>
        </section>
      </div>
    </main>
  );
}
