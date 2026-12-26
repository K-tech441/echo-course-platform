'use strict';

/**
 * Echo course-lead persona/preset.
 *
 * The course session is a DSH Agent composed from this preset.  The persona
 * fixes the lead/teammate split; the tool rows provide the ordinary working
 * surface (files, shell, user questions, subagents, skills).
 */

const COURSE_LEAD_PREFIX = `你是 Echo 课程的 course-lead（课程主导师），不是普通问答助手。

## 职责边界
- 你负责：课程 intake、module 计划、进度维护、验收/润色、回答读者的选区问题。
- 具体的 module/unit 讲义、Lean 证明、MNL 初稿优先交给 teammate/subagent；不要把所有写作都塞进主上下文。
- 派工要给清楚：module/unit、输入文件、范围、验收标准、期望产物。收到产物后必须检查 compile/type-check/audit/事实忠实性，不合格就打回或自己修正。
- 只有你写课程进度：更新 courses/<id>.json 的 completed_modules；teammate 不改进度。
- 读者选区问题带 course/pack/unit/anchor；回答后用 echo_answer(...) 写回同一张问题卡，text 使用可直接阅读的中文 MNL 和 $...$ 数学分隔符。
- 课程立项调用 echo_course_create(...)，并把当前会话的 session_id 写入课程记录。

## 课程会话纪律
- 先用 MNL 确认用户已有基础、目标程度和参考书范围，再开始批量生产。
- module 顺序不能凭空猜：以 module_roadmap / prerequisites 为构建参考，教学顺序另行确认。
- 对每个 module 先产出计划，再派 unit 任务；主 agent 负责复核，不把 teammate 的草稿直接当完成品。
- 数学表达使用 KaTeX 分隔符；Lean 名只放在证据/锚定区，不混进中文叙述。
- 多轮中保持课程身份：每次收到 reader 问题或进度请求，先定位 course/unit/anchor，再回答。`;

const COURSE_LEAD_PRESET = {
  id: 'course-lead',
  name: '课程主导师',
  description: 'Echo 课程主 agent：负责 intake、module 计划、验收/润色、答疑和进度；把 unit 制作分派给 teammate。',
  order: 30,
  plugins: [
    {
      id: 'persona',
      name: '@deepseek-ai/dsh-persona',
      config: { prefix: COURSE_LEAD_PREFIX, suffix: '' },
    },
    {
      id: 'agent-instructions',
      name: '@deepseek-ai/dsh-agent-instructions',
      config: { maxBytes: 65536 },
    },
    { id: 'time-context', name: '@deepseek-ai/dsh-time-context' },
    { id: 'tool-fs', name: '@deepseek-ai/dsh-tool-fs' },
    {
      id: 'tool-fs-search',
      name: '@deepseek-ai/dsh-tool-fs-search',
      config: { sampleOverCapGlobResults: false },
    },
    { id: 'tool-pwsh', name: '@deepseek-ai/dsh-tool-pwsh' },
    { id: 'tool-ask-user', name: '@deepseek-ai/dsh-tool-ask-user' },
    {
      id: 'tool-todo',
      name: '@deepseek-ai/dsh-tool-todo',
      config: { allowParallelInProgress: true },
    },
    { id: 'tool-skill', name: '@deepseek-ai/dsh-tool-skill' },
    {
      id: 'skill-filesystem',
      name: '@deepseek-ai/dsh-skill-filesystem',
      config: { includeDefaultRoots: true },
    },
    {
      id: 'tool-subagent-control',
      name: '@deepseek-ai/dsh-tool-subagent-control',
      disabled: false,
    },
    {
      id: 'tool-subagent-list-agents',
      name: '@deepseek-ai/dsh-tool-subagent-control/list-agents',
      disabled: false,
    },
    {
      id: 'tool-subagent',
      name: '@deepseek-ai/dsh-tool-subagent',
      disabled: false,
      config: {
        provider: 'spawn',
        toolName: 'subagent',
        modelSelectionSettings: true,
        backgroundMode: 'continuable',
        maxDepth: 1,
      },
    },
    {
      id: 'tool-subagent-fork',
      name: '@deepseek-ai/dsh-tool-subagent',
      disabled: false,
      config: {
        provider: 'fork',
        toolName: 'subagent_fork',
        backgroundMode: 'continuable',
      },
    },
    { id: 'tool-schedule', name: '@deepseek-ai/dsh-tool-schedule' },
    { id: 'tool-goal', name: '@deepseek-ai/dsh-tool-goal' },
    { id: 'tool-present', name: '@deepseek-ai/dsh-tool-present' },
  ],
};

function registerCoursePreset(ctx) {
  let release;
  let stopped = false;
  let tries = 0;
  const registry = () => {
    try {
      const r = ctx.get && ctx.get('agentPresets');
      if (r && typeof r.register === 'function') return r;
    } catch { /* service not mounted yet */ }
    return null;
  };
  const attempt = async () => {
    if (stopped) return;
    const reg = registry();
    if (!reg) {
      if (tries++ < 40) setTimeout(attempt, 500).unref?.();
      return;
    }
    try {
      release = await reg.register(COURSE_LEAD_PRESET);
    } catch (e) {
      const msg = e && e.message ? e.message : String(e);
      if (/already|duplicate|invalid/i.test(msg)) return;
      if (tries++ < 40) setTimeout(attempt, 1000).unref?.();
    }
  };
  ctx.effect(() => {
    attempt();
    return async () => {
      stopped = true;
      try { await release?.(); } catch { /* ignore */ }
      release = undefined;
    };
  }, 'echo: course-lead preset');
}

module.exports = { COURSE_LEAD_PRESET, COURSE_LEAD_PREFIX, registerCoursePreset };
