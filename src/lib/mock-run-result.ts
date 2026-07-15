export type StoredSubmission = {
  platform?: "xiaohongshu";
  contentGoal?: string;
  existingContent?: string;
  userProfile?: string;
  constraints?: string[];
  mode?: "single_round" | "deep";
};

export type AgentScores = {
  creator: number;
  user: number;
  platform: number;
  overall: number;
};

export type CandidateResult = {
  versionId: string;
  rank: number;
  title: string;
  body: string;
  topicTags: string[];
  coverSuggestion: string;
  strategyTags: string[];
  revisionReason: string;
  riskWarning: string;
  publishingSuggestion: string;
  riskLevel: "低风险" | "中风险" | "高风险";
  recommendationReason: string;
  scores: AgentScores;
};

export type RunResult = {
  taskId: string;
  status: "completed";
  platform: "小红书";
  mode: "默认单轮" | "深度模式";
  contentGoal: string;
  userProfileLabel: string;
  finalRecommendation: CandidateResult;
  candidates: CandidateResult[];
  deepModeProgress?: DeepModeProgress;
};

export type DeepRoundProgress = {
  roundNumber: number;
  status: "completed" | "running" | "pending";
  statusLabel: "已完成" | "进行中" | "等待中";
  topCandidateId: string;
  overallScore: number;
  summary: string;
};

export type DeepModeProgress = {
  executionStatus: "completed" | "running";
  executionStatusLabel: "已完成" | "进行中";
  currentRound: number;
  maxRounds: number;
  convergenceStatus: "已收敛" | "达到最大轮次";
  convergenceReason: string;
  strategyPath: string[];
  rounds: DeepRoundProgress[];
};

export type HistoryTaskSummary = {
  taskId: string;
  title: string;
  platform: "小红书";
  status: "completed" | "running" | "failed";
  statusLabel: "已完成" | "运行中" | "失败";
  createdAt: string;
  finalScore: number;
  href: string;
};

const profileLabels: Record<string, string> = {
  auto: "系统自动检测：AI 副业新手",
  rational: "理性分析型",
  benefit_oriented: "利益导向型",
  emotional: "情绪驱动型",
  trend_following: "跟风型"
};

export function buildMockRunResult(taskId: string, submission?: StoredSubmission | null): RunResult {
  const contentGoal =
    submission?.contentGoal?.trim() || "优化 AI 副业内容，提高点击和收藏，但不要标题党";
  const userProfileLabel = profileLabels[submission?.userProfile || "auto"] || "系统自动检测：AI 副业新手";
  const constraints = submission?.constraints?.length ? submission.constraints.join("、") : "真实、实用、避免承诺具体收益";

  const candidates: CandidateResult[] = [
    {
      versionId: "version-c",
      rank: 1,
      title: "普通人用 AI 做副业前，先搞懂这 3 个低风险入口",
      body:
        "很多人想用 AI 做副业，但真正卡住的不是工具，而是不知道先从哪里开始。第一步先选低风险场景，例如资料整理、内容改写和行业案例拆解。第二步把任务拆成可验证的小交付，不承诺收益，只记录效率变化。第三步用一周时间测试一个方向，保留能稳定复用的流程，再决定是否扩大投入。",
      topicTags: ["#AI副业", "#小红书运营", "#职场成长", "#效率工具"],
      coverSuggestion: "封面用「3 个低风险入口」作为主标题，配工具清单和步骤编号。",
      strategyTags: ["低风险", "实用清单", "新手友好", "可信表达"],
      revisionReason: `保留 AI 副业吸引力，同时加入边界条件和具体步骤，满足约束：${constraints}。`,
      riskWarning: "避免写具体收益金额、保底结果和照做就行等不可验证承诺。",
      publishingSuggestion: "建议晚间发布，评论区引导用户补充自己的工具使用场景，提高收藏和讨论。",
      riskLevel: "低风险",
      recommendationReason: "在用户兴趣、平台风险和内容可执行性之间最均衡，适合作为最终推荐版本。",
      scores: {
        creator: 84,
        user: 88,
        platform: 90,
        overall: 87.7
      }
    },
    {
      versionId: "version-b",
      rank: 2,
      title: "我把 AI 副业拆成 4 步，新手也能照着做第一步",
      body:
        "AI 副业不是先找风口，而是先找到一个自己能持续交付的小任务。可以从内容整理、PPT 初稿、选题库搭建和资料摘要开始。每个方向都先做一次样品，再判断是否有真实需求。这样做的好处是成本低、反馈快，也更容易发现自己适合的细分方向。",
      topicTags: ["#AI工具", "#副业思路", "#新手入门", "#内容创作"],
      coverSuggestion: "封面突出「4 步拆解」，用步骤条展示从工具到交付的流程。",
      strategyTags: ["步骤化", "利益导向", "温和转化"],
      revisionReason: "把泛泛的副业方向改成可执行步骤，但标题吸引力略弱于最终推荐版本。",
      riskWarning: "需要避免把个体经验包装成普遍可复制结果。",
      publishingSuggestion: "正文末尾可以加入收藏提示，并邀请用户说出当前最想尝试的 AI 工具。",
      riskLevel: "低风险",
      recommendationReason: "平台友好且信息密度稳定，但传播钩子不如第一名清晰。",
      scores: {
        creator: 80,
        user: 82,
        platform: 87,
        overall: 83.4
      }
    },
    {
      versionId: "version-a",
      rank: 3,
      title: "想靠 AI 副业破局？先别急着追热门项目",
      body:
        "追热门项目很容易让人忽略自己的时间、技能和资源边界。更稳妥的方法是先盘点自己能提供的价值，再选择 AI 能放大的环节。例如写作、整理、设计和分析，都可以先做一个小案例。副业的关键不是立刻变现，而是建立可以被验证的能力样本。",
      topicTags: ["#副业认知", "#AI学习", "#个人成长", "#小红书笔记"],
      coverSuggestion: "封面采用反差式标题「先别追热门」，搭配能力清单。",
      strategyTags: ["认知纠偏", "风险克制", "共鸣切入"],
      revisionReason: "降低营销感并强化认知价值，但行动路径还可以更具体。",
      riskWarning: "不要加入焦虑式表达或对收益的强暗示。",
      publishingSuggestion: "适合配合个人经历发布，增强真实感和评论互动。",
      riskLevel: "中风险",
      recommendationReason: "共鸣较强，但实操价值和平台推荐确定性低于前两个版本。",
      scores: {
        creator: 78,
        user: 76,
        platform: 74,
        overall: 76.0
      }
    }
  ];

  const isDeepMode = submission?.mode === "deep" || taskId.includes("deep");
  const deepModeProgress: DeepModeProgress | undefined = isDeepMode
    ? {
        executionStatus: "completed",
        executionStatusLabel: "已完成",
        currentRound: 3,
        maxRounds: 3,
        convergenceStatus: "已收敛",
        convergenceReason: "连续两轮最高分策略保持低风险清单型表达，综合分提升低于阈值。",
        strategyPath: [
          "第 1 轮：保留 AI 副业主题，识别标题承诺过强和行动路径不够清晰",
          "第 2 轮：降低收益暗示，加入可验证步骤和边界条件",
          "第 3 轮：稳定为低风险、实用清单、新手友好的最终版本"
        ],
        rounds: [
          {
            roundNumber: 1,
            status: "completed",
            statusLabel: "已完成",
            topCandidateId: "round-1-version-b",
            overallScore: 81.6,
            summary: "完成三候选生成、用户模拟和平台评估，发现标题吸引力与风险控制冲突。"
          },
          {
            roundNumber: 2,
            status: "completed",
            statusLabel: "已完成",
            topCandidateId: "round-2-version-c",
            overallScore: 86.2,
            summary: "根据调整指令降低营销感，增强步骤化表达，平台风险降至低风险。"
          },
          {
            roundNumber: 3,
            status: "completed",
            statusLabel: "已完成",
            topCandidateId: "round-3-version-c",
            overallScore: 87.7,
            summary: "最高分策略保持稳定，输出最终推荐版本和策略路径。"
          }
        ]
      }
    : undefined;

  return {
    taskId,
    status: "completed",
    platform: "小红书",
    mode: isDeepMode ? "深度模式" : "默认单轮",
    contentGoal,
    userProfileLabel,
    finalRecommendation: candidates[0],
    candidates,
    deepModeProgress
  };
}

export function getMockHistoryTasks(submission?: StoredSubmission | null): HistoryTaskSummary[] {
  const latestResult = buildMockRunResult("local-preview", submission);

  return [
    {
      taskId: "local-preview",
      title: latestResult.contentGoal,
      platform: latestResult.platform,
      status: "completed",
      statusLabel: "已完成",
      createdAt: "2026-07-05 21:10",
      finalScore: latestResult.finalRecommendation.scores.overall,
      href: "/runs/local-preview"
    },
    {
      taskId: "sample-ai-side-business",
      title: "优化 AI 副业内容，提高点击和收藏",
      platform: "小红书",
      status: "completed",
      statusLabel: "已完成",
      createdAt: "2026-07-05 20:35",
      finalScore: 86.4,
      href: "/runs/sample-ai-side-business"
    },
    {
      taskId: "sample-title-risk-check",
      title: "检测高风险标题并改写为可信版本",
      platform: "小红书",
      status: "completed",
      statusLabel: "已完成",
      createdAt: "2026-07-05 19:50",
      finalScore: 81.2,
      href: "/runs/sample-title-risk-check"
    },
    {
      taskId: "sample-deep-mode-run",
      title: "深度模式优化 AI 副业小红书笔记",
      platform: "小红书",
      status: "completed",
      statusLabel: "已完成",
      createdAt: "2026-07-05 18:30",
      finalScore: 87.7,
      href: "/runs/sample-deep-mode-run"
    }
  ];
}
