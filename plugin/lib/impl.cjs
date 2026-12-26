/**
 * @local/dsh-echo — Echo 反向教学（CommonJS，同步 apply）
 *
 * 提供 8 个工具（全部走 echo/dsh_bridge.py 的 JSON 桥）：
 *   echo_status / echo_plan / echo_next / echo_gate /
 *   echo_frontier / echo_coverage / echo_render / echo_gen
 *
 * 并把「area → 模块 → frontier → 讲义」的流程契约注入系统提示。
 * 判据（E1–E18）不在本插件实现，只调用仓库的 echo gate（唯一实现）。
 */
'use strict';

const fs = require('node:fs');
const path = require('node:path');
const { execFile } = require('node:child_process');
const { registerCoursePreset } = require('./course-preset.cjs');

const CONTRACT_VERSION = 'course-v1';

const DEFAULTS = {
  enabled: true,
  repo: 'D:/AI4math teaching',
  python: 'C:/Users/Lenovo/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe',
  pack: 'spike',
  injectContract: true,
  promptOrder: 860,
  timeoutMs: 600000,
};

const CONTRACT = [
  '■ Echo 反向教学（mathlib → 讲义）· course/module/unit',
  '当前主线：Mathlib module → beta pack → units（单卡）→ course → module list → unit list → reader。',
  'module 是 import/构建单位；unit 是 source declaration group / 单卡阅读单位；course 是课程入口与进度容器。',
  '讲义粒度只按 beta unit（source declaration group / 单卡）；section 只是源码/展示容器，不是 unit。',
  '课程会话：一门课 = 一个 DSH session，使用 course-lead preset；main agent = course lead，teammate/subagent 负责具体 unit/证明/MNL；主 agent 负责 intake、验收/润色、答疑和进度。',
  '工具：echo_status · echo_plan · echo_next · echo_show · echo_brief · echo_spec · echo_gate · echo_frontier · echo_coverage · echo_render · echo_gen · echo_course_create · echo_answer。',
  '课程平台：echo_course_create 把课程 intake 写入 courses/<id>.json；课程页根据 completed_modules + prerequisites 显示 learned/available/blocked。',
  '纪律：',
  '· 展示单元调用 echo_show(pack, unit)：客户端自动全屏；不要给链接、不要让用户自己点。',
  '· beta fact source 是 units.json + local Lean files；statement_nl / proof_nl 必须完成并过 beta_pipeline audit。',
  '· 每个 fact claim 必须 prose+formal 双轨；formal 用标准数学记号，不是 Lean；目标是零表述追问，Lean 名只放锚定表/代码块。',
  '· beta gate 认 beta_pipeline：coverage / lint / compile / check-types / audit；catalog 和课程进度只由报告与 course 记录生成。',
  '· 课程平台以 course 页面为入口；展示单元用 echo_show，进度以 course.completed_modules 为准。',
].join('\n');

const txt = (s) => [{ type: 'text', text: String(s == null ? '' : s) }];

function params(properties, required) {
  const out = { type: 'object', properties: properties || {} };
  if (required && required.length) out.required = required.slice();
  out.additionalProperties = false;
  return out;
}

const tail = (s, n) => {
  const t = String(s == null ? '' : s).trim();
  return t.length <= n ? t : '…' + t.slice(t.length - n);
};

function resolveConfig(raw) {
  const c = { ...DEFAULTS, ...(raw || {}) };
  c.repo = String(c.repo || '').trim();
  c.python = String(c.python || '').trim();
  c.pack = String(c.pack || 'spike').trim();
  c.timeoutMs = Number(c.timeoutMs) || DEFAULTS.timeoutMs;
  return c;
}

function bridgeArgs(cmd, args) {
  const out = [];
  for (const [k, v] of Object.entries(args || {})) {
    if (v === undefined || v === null || v === false) continue;
    const flag = '--' + k.replace(/[A-Z]/g, (m) => '-' + m.toLowerCase());
    if (v === true) out.push(flag);
    else out.push(flag, String(v));
  }
  return out;
}

/** 调 Python 桥；返回 {ok, data, stderr}。 */
function runBridge(config, cmd, args) {
  return new Promise((resolve) => {
    if (!config.repo) {
      resolve({ ok: false, error: 'config.repo 未设置' });
      return;
    }
    if (!config.python) {
      resolve({ ok: false, error: 'config.python 未设置' });
      return;
    }
    const env = {
      ...process.env,
      PYTHONPATH: config.repo,
      PYTHONIOENCODING: 'utf-8',
      PYTHONUTF8: '1',
    };
    execFile(
      config.python,
      ['-m', 'echo.dsh_bridge', cmd, ...bridgeArgs(cmd, args)],
      { cwd: config.repo, env, timeout: config.timeoutMs, maxBuffer: 32 * 1024 * 1024, windowsHide: true },
      (err, stdout, stderr) => {
        const text = String(stdout || '').trim();
        const line = text.split(/\r?\n/).filter(Boolean).pop() || '';
        let data = null;
        try {
          data = JSON.parse(line);
        } catch {
          data = null;
        }
        if (!data) {
          resolve({
            ok: false,
            error: (err && err.message) || '桥没有返回 JSON',
            stderr: tail(stderr, 2000),
            stdout: tail(stdout, 2000),
          });
          return;
        }
        resolve({ ok: data.ok !== false, data, stderr: tail(stderr, 1000) });
      },
    );
  });
}

function reportOf(data) {
  if (!data || typeof data !== 'object') return String(data);
  if (data.ok === false) return '失败：' + (data.error || JSON.stringify(data));
  return JSON.stringify(data, null, 2);
}

function makeTool(ctx, config, spec) {
  ctx.effect(() => ctx.tools.register({
    name: spec.name,
    description: spec.description,
    parameters: params(spec.properties || {}, spec.required || []),
    output: {
      schema: {
        type: 'object',
        additionalProperties: false,
        properties: {
          ok: { type: 'boolean' },
          report: { type: 'string' },
        },
        required: ['ok', 'report'],
      },
      render: (_args, value) => txt(value.report),
    },
    presentCall: (a) => ({ card: 'generic', title: spec.title + (a && a.pack ? ' · ' + a.pack : ''), kind: 'other' }),
    async execute(args) {
      const a = { ...(args || {}) };
      if (spec.name !== 'echo_status') a.pack = a.pack || config.pack;
      const r = await runBridge(config, spec.bridge || spec.name.replace(/^echo_/, ''), a);
      const report = r.ok ? spec.report(r.data) : '失败：' + (r.error || '未知错误') + (r.stderr ? '\n' + r.stderr : '');
      return { ok: !!r.ok, report };
    },
  }));
}

function apply(ctx, rawConfig) {
  const config = resolveConfig(rawConfig);
  if (!config.enabled) return;

  if (config.injectContract) {
    const prompt = typeof ctx.get === 'function' ? ctx.get('systemPrompt') : null;
    if (prompt && typeof prompt.section === 'function') {
      ctx.effect(() => prompt.section({
        name: 'echo-contract',
        order: config.promptOrder,
        text: '【Echo ' + CONTRACT_VERSION + '】\n' + CONTRACT,
      }));
    } else if (prompt && typeof prompt.context === 'function') {
      ctx.effect(() => prompt.context({
        name: 'echo-contract',
        order: config.promptOrder,
        text: '【Echo ' + CONTRACT_VERSION + '】\n' + CONTRACT,
      }));
    } else {
      console.warn('[echo] systemPrompt 服务不可用；流程契约未注入');
    }
  }

  makeTool(ctx, config, {
    name: 'echo_status',
    title: 'Echo 现状',
    description: 'Echo 分支现状：area/目标/frontier/known、plan 统计、单元判据、台账已验。只读。',
    properties: { pack: { type: 'string', description: '分支 pack 名，默认 config.pack' } },
    report: (d) => reportOf(d),
  });

  makeTool(ctx, config, {
    name: 'echo_plan',
    title: 'Echo 计划',
    description: '重算并返回学习序：mode=import（模块 import + 模块内 A/B，默认）或 learn（纯 A/B）。含序列、模块束、可选分层。',
    properties: {
      pack: { type: 'string' },
      mode: { type: 'string', enum: ['import', 'learn', 'topic'] },
      limit: { type: 'integer', description: '返回前 N 个原子，默认 20' },
      withLayers: { type: 'boolean', description: '同时返回模块分层（同层=偏序不可比）' },
    },
    report: (d) => {
      if (!d.ok) return reportOf(d);
      const s = d.stats || {};
      const lines = [
        `pack=${d.pack} mode=${d.mode} atoms=${s.atoms} content=${s.content_atoms} base=${s.base_atoms}`,
        `modules=${s.modules} import_edges=${s.import_edges} bundles=${s.bundles} violations=${s.violations} cycles=${s.cycles}`,
        '',
        ...(d.sequence || []).map((x, i) => `${i + 1}. rank${x.rank} ${x.atom}  [${(x.module || '').split('.').pop()}]${x.doc_debt ? ' · 文档债' : ''}`),
      ];
      if (d.layers && d.layers.length) {
        lines.push('', '分层（同层可交换）:');
        for (const g of d.layers) lines.push(`  L${g.level}: ${g.modules.length} 模块 / ${g.atoms} 原子`);
      }
      return lines.join('\n');
    },
  });

  makeTool(ctx, config, {
    name: 'echo_next',
    title: 'Echo 下一讲',
    description: '按 plan 序 + 台账，返回还没「已验」的前 N 个原子。',
    properties: { pack: { type: 'string' }, limit: { type: 'integer' } },
    report: (d) => d.ok
      ? (d.next || []).map((x, i) => `${i + 1}. rank${x.rank} ${x.atom} [${(x.module || '').split('.').pop()}]`).join('\n')
      : reportOf(d),
  });

  makeTool(ctx, config, {
    name: 'echo_show',
    title: 'Echo 展示讲义',
    description: '在用户屏幕上自动打开讲义（全屏阅读器）。写 show 状态，客户端轮询到后打开右侧栏全屏；用户无需点击。',
    properties: {
      pack: { type: 'string' },
      unit: { type: 'string', description: '单元号，例如 0001' },
      course: { type: 'string', description: '课程 id（可选）' },
    },
    required: ['unit'],
    bridge: 'show',
    report: (d) => d.ok
      ? `已请求展示：pack=${d.pack} unit=${d.unit}（客户端将自动打开全屏讲义）`
      : reportOf(d),
  });

  makeTool(ctx, config, {
    name: 'echo_brief',
    title: 'Echo 讲义 brief',
    description: '把一个原子打包成讲义生成输入：可引用 doc 原文（带 pointer/哈希）、binder、A/B 依赖、课程前后位置、学员已知/前沿、类型模板。',
    properties: {
      pack: { type: 'string' },
      unit: { type: 'string' },
      atom: { type: 'string' },
      concept: { type: 'string', description: 'concept id 或 label；与 unit/atom 三选一' },
    },
    bridge: 'brief',
    report: (d) => d.ok ? (d.markdown || reportOf(d)) : reportOf(d),
  });

  makeTool(ctx, config, {
    name: 'echo_spec',
    title: 'Echo 讲义规格',
    description: '校验一个单元的 spec（E11–E16）：claim 账本、例子、假设 witness、证明 provenance、练习、润色字段。',
    properties: {
      pack: { type: 'string' },
      unit: { type: 'string', description: '单元号，例如 0001' },
    },
    required: ['unit'],
    bridge: 'spec',
    report: (d) => {
      if (!d.ok && !d.groups) return reportOf(d)
      return Object.entries(d.groups || {}).map(([k, v]) =>
        v.length ? `${k} fail\n  - ` + v.join('\n  - ') : `${k} ok`).join('\n')
    },
  });

  makeTool(ctx, config, {
    name: 'echo_gate',
    title: 'Echo 门禁',
    description: '跑 E1–E18 判据与门禁（会调用 Lean 编译，较慢）。返回每单元 verdict 与 gate。判据唯一实现在仓库。',
    properties: {
      pack: { type: 'string' },
      noSig: { type: 'boolean', description: '跳过 E1 现场探针复核' },
      strict: { type: 'boolean', description: 'E13/E14/E16 也参与 gate' },
    },
    report: (d) => {
      if (!d.ok && !d.units) return reportOf(d);
      const lines = [`pack=${d.pack} gate=${d.gate}`];
      for (const [u, v] of Object.entries(d.units || {})) {
        lines.push(`${u}: ` + Object.entries(v).map(([k, x]) => `${k}=${x.status}`).join(' '));
      }
      return lines.join('\n');
    },
  });

  makeTool(ctx, config, {
    name: 'echo_frontier',
    title: 'Echo 基础前沿',
    description: '列闭包底部候选（按模块聚合；filter=base 看被 base 前缀静默切掉的组，content 看剩余入口）。只列候选，不自动决定。',
    properties: { pack: { type: 'string' }, filter: { type: 'string', enum: ['all', 'base', 'content'] }, limit: { type: 'integer' } },
    report: (d) => d.ok
      ? (d.groups || []).map((g) => `[${g.auto_base ? 'base' : 'content'}] ${g.module} leaves=${g.leaves}/${g.atoms_in_module} undergrad=${g.undergrad_hits} debt=${g.debt}`).join('\n')
      : reportOf(d),
  });

  makeTool(ctx, config, {
    name: 'echo_coverage',
    title: 'Echo 参考覆盖',
    description: '用 undergrad/overview 参考地图查分支覆盖（只查漏，不排序）。',
    properties: { pack: { type: 'string' }, source: { type: 'string', enum: ['undergrad', 'overview'] }, section: { type: 'string' } },
    report: (d) => d.ok
      ? `covered=${d.covered}/${d.entries}\n` + (d.missing_list || []).slice(0, 15).map((x) => `  - ${x.concept} (${x.decl})`).join('\n')
      : reportOf(d),
  });

  makeTool(ctx, config, {
    name: 'echo_render',
    title: 'Echo 渲染',
    description: '把 units/*.json 渲染成 Markdown（packs/<pack>/render/）。',
    properties: { pack: { type: 'string' } },
    report: (d) => d.ok ? (d.rendered || []).join('\n') : reportOf(d),
  });

  makeTool(ctx, config, {
    name: 'echo_gen',
    title: 'Echo 草稿',
    description: '按 plan 前 N 个未覆盖原子生成单元骨架草稿（drafts/，不算完成，不进 gate）。',
    properties: { pack: { type: 'string' }, limit: { type: 'integer' } },
    report: (d) => d.ok ? (d.drafts || []).join('\n') : reportOf(d),
  });

  makeTool(ctx, config, {
    name: 'echo_course_create',
    title: 'Echo 课程立项',
    description: '把 agent 课程 intake 的结果写成一个课程记录（courses/<id>.json + index），并按 beta module roadmap 生成 module prerequisites。modules 使用逗号分隔的 beta pack 名。',
    properties: {
      topic: { type: 'string', description: '课程主题，例如 测度论' },
      course_id: { type: 'string', description: '可选的 ascii id，例如 measure-theory' },
      background: { type: 'string', description: '用户已有基础（MNL 简述）' },
      depth: { type: 'string', description: '目标程度/参考书范围' },
      reference: { type: 'string', description: '参考书或目录' },
      modules: { type: 'string', description: 'beta pack 列表，逗号分隔，例如 beta-outermeasure,beta-dirac-def,beta-trim' },
      completed: { type: 'string', description: '已完成 module id 列表，逗号分隔' },
      session_id: { type: 'string', description: '课程专用 DSH session_id（由课程页新建会话时传入）' },
    },
    required: ['topic'],
    bridge: 'course-create',
    report: (d) => d.ok
      ? `已立项 course=${d.course_id}\n` + (d.modules || []).map((m) => `${m.order}. ${m.title} [${m.pack}] prerequisites=${(m.prerequisites || []).join(',') || 'none'}`).join('\n')
      : reportOf(d),
  });

  makeTool(ctx, config, {
    name: 'echo_answer',
    title: 'Echo 回答写回阅读页',
    description: '把对选区问题的回答写到阅读页可轮询的 answer 文件；读者页会按 pack/unit/anchor 显示。回答应包含可直接阅读的数学解释。',
    properties: {
      pack: { type: 'string', description: 'beta pack，例如 beta-trim' },
      course: { type: 'string', description: '课程 id，例如 measure-theory' },
      unit: { type: 'string', description: '单元号，例如 U005' },
      anchor: { type: 'string', description: 'reader 的 data-anchor' },
      text: { type: 'string', description: '要显示在阅读页的回答（支持 $...$ KaTeX）' },
    },
    required: ['text'],
    bridge: 'answer',
    report: (d) => d.ok ? `已写回答：anchor=${d.anchor || '(none)'} · ${String(d.text || '').slice(0, 80)}` : reportOf(d),
  });

  registerCoursePreset(ctx);

  registerWeb(ctx, config);

  console.log('[echo] Echo ' + CONTRACT_VERSION + ' · pack ' + config.pack + ' · repo ' + config.repo);
}

// ---------------------------------------------------------------- Web 半

const LESSON = path.join(__dirname, '..', 'viewer', 'lesson.html');
const BETA_VIEWER = path.join(__dirname, '..', 'viewer', 'beta.html');
const COURSE_VIEWER = path.join(__dirname, '..', 'viewer', 'course.html');
const MODULE_VIEWER = path.join(__dirname, '..', 'viewer', 'module.html');
const SELECTION_ASK = path.join(__dirname, '..', 'viewer', 'selection-ask.js');

function send(res, status, type, body) {
  res.statusCode = status;
  res.setHeader('content-type', type);
  res.setHeader('cache-control', 'no-store');
  res.end(body);
}

function registerWeb(ctx, config) {
  const web = ctx.webServer;
  if (!web || typeof web.register !== 'function') {
    console.warn('[echo] webServer 不可用；课程页未注册');
    return;
  }

  const page = async (req, res) => {
    if (req.method !== 'GET' && req.method !== 'HEAD') return send(res, 405, 'text/plain; charset=utf-8', 'method not allowed');
    try {
      const body = await fs.promises.readFile(COURSE_VIEWER);
      return send(res, 200, 'text/html; charset=utf-8', req.method === 'HEAD' ? undefined : body);
    } catch (e) {
      return send(res, 404, 'text/plain; charset=utf-8', 'missing viewer/course.html');
    }
  };
  for (const p of ['/plugins/echo', '/plugins/echo/', '/plugins/echo/index.html']) {
    ctx.effect(() => web.register({ kind: 'exact', path: p, handler: page }));
  }

  ctx.effect(() => web.register({
    kind: 'exact',
    path: '/plugins/echo/beta.html',
    async handler(req, res) {
      if (req.method !== 'GET' && req.method !== 'HEAD') return send(res, 405, 'text/plain; charset=utf-8', 'method not allowed');
      try {
        const body = await fs.promises.readFile(BETA_VIEWER);
        return send(res, 200, 'text/html; charset=utf-8', req.method === 'HEAD' ? undefined : body);
      } catch {
        return send(res, 404, 'text/plain; charset=utf-8', 'missing viewer/beta.html');
      }
    },
  }));

  ctx.effect(() => web.register({
    kind: 'exact',
    path: '/plugins/echo/selection-ask.js',
    async handler(req, res) {
      if (req.method !== 'GET' && req.method !== 'HEAD') return send(res, 405, 'text/plain; charset=utf-8', 'method not allowed');
      try {
        const body = await fs.promises.readFile(SELECTION_ASK);
        return send(res, 200, 'application/javascript; charset=utf-8', req.method === 'HEAD' ? undefined : body);
      } catch {
        return send(res, 404, 'text/plain; charset=utf-8', 'missing viewer/selection-ask.js');
      }
    },
  }));

  for (const [route, file] of [
    ['/plugins/echo/course.html', 'course.html'],
    ['/plugins/echo/module.html', 'module.html'],
  ]) {
    ctx.effect(() => web.register({
      kind: 'exact',
      path: route,
      async handler(req, res) {
        if (req.method !== 'GET' && req.method !== 'HEAD') return send(res, 405, 'text/plain; charset=utf-8', 'method not allowed');
        try {
          const body = await fs.promises.readFile(path.join(__dirname, '..', 'viewer', file));
          return send(res, 200, 'text/html; charset=utf-8', req.method === 'HEAD' ? undefined : body);
        } catch {
          return send(res, 404, 'text/plain; charset=utf-8', 'missing viewer/' + file);
        }
      },
    }));
  }

  ctx.effect(() => web.register({
    kind: 'exact',
    path: '/plugins/echo/lesson.html',
    async handler(req, res) {
      if (req.method !== 'GET' && req.method !== 'HEAD') return send(res, 405, 'text/plain; charset=utf-8', 'method not allowed');
      try {
        const body = await fs.promises.readFile(LESSON);
        return send(res, 200, 'text/html; charset=utf-8', req.method === 'HEAD' ? undefined : body);
      } catch {
        return send(res, 404, 'text/plain; charset=utf-8', 'missing viewer/lesson.html');
      }
    },
  }));

  ctx.effect(() => web.register({
    kind: 'prefix',
    path: '/plugins/echo/api',
    async handler(req, res) {
      if (req.method !== 'GET' && req.method !== 'HEAD') return send(res, 405, 'text/plain; charset=utf-8', 'method not allowed');
      const u = new URL(req.url, 'http://local');
      const pack = u.searchParams.get('pack') || config.pack;
      const tailPath = u.pathname.slice('/plugins/echo/api'.length);
      let cmd = '';
      let args = { pack };
      if (tailPath === '/beta/catalog') {
        try {
          const body = await fs.promises.readFile(path.join(config.repo, 'packs', 'validation', 'catalog.json'), 'utf8');
          return send(res, 200, 'application/json; charset=utf-8', req.method === 'HEAD' ? undefined : body);
        } catch {
          return send(res, 404, 'application/json; charset=utf-8', JSON.stringify({ ok: false, error: 'missing beta catalog' }));
        }
      }
      else if (tailPath === '/courses') {
        try {
          const body = await fs.promises.readFile(path.join(config.repo, 'courses', 'index.json'), 'utf8');
          return send(res, 200, 'application/json; charset=utf-8', req.method === 'HEAD' ? undefined : body);
        } catch {
          return send(res, 404, 'application/json; charset=utf-8', JSON.stringify({ ok: false, error: 'missing courses/index.json' }));
        }
      }
      else if (tailPath === '/course') {
        const course = u.searchParams.get('course') || 'measure-theory';
        if (!/^[A-Za-z0-9_-]+$/.test(course)) return send(res, 400, 'application/json; charset=utf-8', JSON.stringify({ ok: false, error: 'bad course id' }));
        try {
          const body = await fs.promises.readFile(path.join(config.repo, 'courses', course + '.json'), 'utf8');
          return send(res, 200, 'application/json; charset=utf-8', req.method === 'HEAD' ? undefined : body);
        } catch {
          return send(res, 404, 'application/json; charset=utf-8', JSON.stringify({ ok: false, error: 'missing course ' + course }));
        }
      }
      else if (tailPath === '/show') {
        try {
          const text = await fs.promises.readFile(path.join(config.repo, 'packs', '.echo-show.json'), 'utf8');
          return send(res, 200, 'application/json; charset=utf-8', req.method === 'HEAD' ? undefined : text);
        } catch {
          return send(res, 200, 'application/json; charset=utf-8', JSON.stringify({ ok: true, none: true }));
        }
      }
      else if (tailPath === '/answer') {
        try {
          const course = u.searchParams.get('course') || '';
          const safe = course.replace(/[^A-Za-z0-9_-]+/g, '_').replace(/^_+|_+$/g, '') || '_';
          const file = course
            ? path.join(config.repo, 'packs', '.echo-answers', safe + '.json')
            : path.join(config.repo, 'packs', '.echo-answer.json');
          const text = await fs.promises.readFile(file, 'utf8');
          return send(res, 200, 'application/json; charset=utf-8', req.method === 'HEAD' ? undefined : text);
        } catch {
          return send(res, 200, 'application/json; charset=utf-8', JSON.stringify({ ok: true, none: true }));
        }
      }
      else return send(res, 404, 'application/json; charset=utf-8', JSON.stringify({ ok: false, error: 'unknown api ' + tailPath }));
      const r = await runBridge(config, cmd, args);
      return send(res, 200, 'application/json; charset=utf-8', JSON.stringify(r.data || { ok: false, error: r.error }));
    },
  }));

  ctx.effect(() => web.register({
    kind: 'prefix',
    path: '/plugins/echo/vendor',
    async handler(req, res) {
      if (req.method !== 'GET' && req.method !== 'HEAD') return send(res, 405, 'text/plain; charset=utf-8', 'method not allowed');
      const u = new URL(req.url, 'http://local');
      const rel = decodeURIComponent(u.pathname.slice('/plugins/echo/vendor/'.length));
      if (!rel || rel.includes('..') || rel.includes('\\')) return send(res, 400, 'text/plain; charset=utf-8', 'bad path');
      const file = path.join(__dirname, '..', 'viewer', 'vendor', rel);
      const ext = path.extname(file).toLowerCase();
      const mime = {
        '.js': 'application/javascript; charset=utf-8',
        '.css': 'text/css; charset=utf-8',
        '.woff2': 'font/woff2',
        '.woff': 'font/woff',
        '.ttf': 'font/ttf',
      }[ext] || 'application/octet-stream';
      try {
        const body = await fs.promises.readFile(file);
        res.statusCode = 200;
        res.setHeader('content-type', mime);
        res.setHeader('cache-control', 'public, max-age=86400');
        res.end(req.method === 'HEAD' ? undefined : body);
      } catch {
        return send(res, 404, 'text/plain; charset=utf-8', 'missing vendor ' + rel);
      }
    },
  }));

  // Beta packs: serve files under packs/validation/<pack>/...
  ctx.effect(() => web.register({
    kind: 'prefix',
    path: '/plugins/echo/beta',
    async handler(req, res) {
      if (req.method !== 'GET' && req.method !== 'HEAD') return send(res, 405, 'text/plain; charset=utf-8', 'method not allowed');
      const u = new URL(req.url, 'http://local');
      const rest = decodeURIComponent(u.pathname.slice('/plugins/echo/beta/'.length));
      const parts = rest.split('/').filter(Boolean);
      if (parts.length < 2 || !parts[0].startsWith('beta-') || parts.some((x) => x === '..' || x.includes('\\'))) {
        return send(res, 400, 'text/plain; charset=utf-8', 'bad beta path');
      }
      const target = path.join(config.repo, 'packs', 'validation', ...parts);
      const ext = path.extname(target).toLowerCase();
      const mime = {
        '.json': 'application/json; charset=utf-8',
        '.md': 'text/markdown; charset=utf-8',
        '.html': 'text/html; charset=utf-8',
        '.js': 'application/javascript; charset=utf-8',
        '.css': 'text/css; charset=utf-8',
        '.woff2': 'font/woff2',
        '.woff': 'font/woff',
        '.ttf': 'font/ttf',
      }[ext] || 'application/octet-stream';
      try {
        const body = await fs.promises.readFile(target);
        return send(res, 200, mime, req.method === 'HEAD' ? undefined : body);
      } catch {
        return send(res, 404, 'text/plain; charset=utf-8', 'missing beta file');
      }
    },
  }));
}

module.exports = { apply, DEFAULTS, CONTRACT_VERSION };
