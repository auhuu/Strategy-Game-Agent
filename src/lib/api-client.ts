import { HistoryTaskSummary, RunResult, StoredSubmission } from "@/lib/mock-run-result";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";

type ApiErrorPayload = {
  error?: {
    message?: string;
  };
};

export async function createTask(payload: StoredSubmission): Promise<RunResult> {
  const response = await fetch(`${API_BASE_URL}/tasks`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      content_goal: payload.contentGoal,
      platform: payload.platform || "xiaohongshu",
      user_profile: payload.userProfile || "auto",
      existing_content: payload.existingContent || null,
      constraints: payload.constraints || [],
      mode: payload.mode || "single_round"
    })
  });

  return parseResponse<RunResult>(response, "创建任务失败");
}

export async function fetchTaskResult(taskId: string): Promise<RunResult> {
  const response = await fetch(`${API_BASE_URL}/tasks/${taskId}`, {
    method: "GET",
    cache: "no-store"
  });

  return parseResponse<RunResult>(response, "读取任务结果失败");
}

export async function fetchHistoryTasks(): Promise<HistoryTaskSummary[]> {
  const response = await fetch(`${API_BASE_URL}/tasks`, {
    method: "GET",
    cache: "no-store"
  });

  return parseResponse<HistoryTaskSummary[]>(response, "读取历史任务失败");
}

async function parseResponse<T>(response: Response, fallbackMessage: string): Promise<T> {
  if (response.ok) {
    return (await response.json()) as T;
  }

  let message = fallbackMessage;
  try {
    const payload = (await response.json()) as ApiErrorPayload;
    message = payload.error?.message || message;
  } catch {
    message = response.statusText || message;
  }

  throw new Error(message);
}
