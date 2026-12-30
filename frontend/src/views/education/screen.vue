<template>
  <div class="edu-screen" ref="screenRef">
    <div class="screen-content">
      <header class="screen-header">
        <h1>2026 学年教学运营可视化大屏</h1>
        <p>大王集团 · 校区经营与教学质量总览</p>
      </header>

      <section class="metric-row">
        <div class="metric-card metric-primary">
          <span>年度作业提交量</span>
          <strong>{{ fmtNum(summary.homeworkSubmit) }}</strong>
        </div>
        <div class="metric-card metric-sky">
          <span>年度考试作答量</span>
          <strong>{{ fmtNum(summary.examSubmit) }}</strong>
        </div>
        <div class="metric-card metric-green">
          <span>平均完成率</span>
          <strong>{{ summary.completionRate }}%</strong>
        </div>
        <div class="metric-card metric-amber">
          <span>同比增长</span>
          <strong>{{ summary.yoy }}%</strong>
        </div>
      </section>

      <section class="screen-grid">
        <el-card class="panel panel-a" shadow="never">
          <template #header>学校作业提交情况</template>
          <div ref="schoolBarRef" class="chart-box"></div>
        </el-card>

        <el-card class="panel panel-b" shadow="never">
          <template #header>各渠道目标完成进度</template>
          <div ref="channelBarRef" class="chart-box"></div>
        </el-card>

        <el-card class="panel panel-c" shadow="never">
          <template #header>任务类型占比</template>
          <div ref="typePieRef" class="chart-box"></div>
        </el-card>

        <el-card class="panel panel-d" shadow="never">
          <template #header>订单来源情况</template>
          <div ref="sourceStackRef" class="chart-box"></div>
        </el-card>

        <el-card class="panel panel-e" shadow="never">
          <template #header>月度趋势</template>
          <div ref="monthTrendRef" class="chart-box"></div>
        </el-card>

        <el-card class="panel panel-f" shadow="never">
          <template #header>与上年对比</template>
          <div ref="yearCompareRef" class="chart-box"></div>
        </el-card>

        <el-card class="panel panel-g" shadow="never">
          <template #header>教师完成榜（Top 8）</template>
          <el-table :data="teacherRank" height="280" size="small" stripe>
            <el-table-column prop="teacher" label="教师" min-width="80" />
            <el-table-column prop="className" label="班级" min-width="90" />
            <el-table-column prop="taskCount" label="任务量" width="80" />
            <el-table-column prop="score" label="完成分" width="90" />
          </el-table>
        </el-card>
      </section>
    </div>
  </div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import * as echarts from 'echarts'

const summary = {
  homeworkSubmit: 58200,
  examSubmit: 10280,
  completionRate: 93.4,
  yoy: 18.98
}

const teacherRank = [
  { teacher: '王晨', className: '一年级1班', taskCount: 430, score: 96 },
  { teacher: '李楠', className: '一年级2班', taskCount: 400, score: 95 },
  { teacher: '赵敏', className: '二年级1班', taskCount: 380, score: 94 },
  { teacher: '陈辉', className: '三年级2班', taskCount: 370, score: 92 },
  { teacher: '周婷', className: '四年级3班', taskCount: 360, score: 91 },
  { teacher: '林雪', className: '五年级1班', taskCount: 350, score: 90 },
  { teacher: '吴迪', className: '五年级2班', taskCount: 340, score: 90 },
  { teacher: '许彬', className: '三年级1班', taskCount: 330, score: 89 }
]

const screenRef = ref(null)
const schoolBarRef = ref(null)
const channelBarRef = ref(null)
const typePieRef = ref(null)
const sourceStackRef = ref(null)
const monthTrendRef = ref(null)
const yearCompareRef = ref(null)

let schoolBarChart = null
let channelBarChart = null
let typePieChart = null
let sourceStackChart = null
let monthTrendChart = null
let yearCompareChart = null
let themeObserver = null
let themeFrame = 0

function fmtNum(value) {
  return Number(value || 0).toLocaleString('zh-CN')
}

/* 读取当前主题（浅色 / html.dark）下的 CSS 变量，供 ECharts 画布同步配色 */
function readChartTheme() {
  const el = screenRef.value || document.documentElement
  const cs = getComputedStyle(el)
  const v = (name, fallback) => (cs.getPropertyValue(name) || fallback).trim()
  return {
    text: v('--pad-text-main', '#1f2937'),
    sub: v('--pad-text-sub', '#64748b'),
    border: v('--pad-border', '#e5e7eb'),
    grid: v('--pad-border-soft', '#eef0f3'),
    panel: v('--pad-panel-bg', '#ffffff'),
    primary: v('--sc-tone-1', '#1f5fbf'),
    sky: v('--sc-tone-2', '#0e7490'),
    green: v('--sc-tone-3', '#15803d'),
    amber: v('--sc-tone-4', '#b45309'),
    slate: v('--sc-slate', '#94a3b8')
  }
}

function axisCommon(t) {
  return {
    axisLine: { lineStyle: { color: t.border } },
    axisTick: { show: false },
    axisLabel: { color: t.sub },
    splitLine: { lineStyle: { color: t.grid } }
  }
}

function legendCommon(t) {
  return { textStyle: { color: t.sub } }
}

function buildOptions(t) {
  const axisX = (data, extra = {}) => ({ type: 'category', data, ...axisCommon(t), ...extra })
  const axisY = (extra = {}) => ({ type: 'value', ...axisCommon(t), ...extra })
  const tooltip = { trigger: 'axis', backgroundColor: t.panel, borderColor: t.border, textStyle: { color: t.text } }

  return {
    schoolBar: {
      animation: false,
      grid: { left: 40, right: 16, top: 24, bottom: 26 },
      tooltip,
      xAxis: axisX(['上海一小', '上海二小', '深圳总校', '杭州一小', '广州一小']),
      yAxis: axisY(),
      series: [{ type: 'bar', data: [2312, 2146, 1920, 1780, 1650], barWidth: 34, itemStyle: { color: t.primary, borderRadius: [4, 4, 0, 0] } }]
    },
    channelBar: {
      animation: false,
      grid: { left: 90, right: 30, top: 24, bottom: 24 },
      tooltip,
      xAxis: { type: 'value', ...axisCommon(t) },
      yAxis: axisX(['会员推荐', 'AI测评', '直播答疑', '家校会', '续费转化']),
      series: [{ type: 'bar', data: [1650, 590, 2070, 1840, 640], barWidth: 18, itemStyle: { color: t.sky, borderRadius: [0, 4, 4, 0] } }]
    },
    typePie: {
      animation: false,
      tooltip: { trigger: 'item', backgroundColor: t.panel, borderColor: t.border, textStyle: { color: t.text } },
      legend: { bottom: 0, ...legendCommon(t) },
      color: [t.primary, t.sky, t.amber, t.slate],
      series: [{
        type: 'pie',
        radius: ['48%', '72%'],
        center: ['50%', '46%'],
        itemStyle: { borderColor: t.panel, borderWidth: 2 },
        label: { color: t.sub },
        data: [
          { name: '作业任务', value: 33.39 },
          { name: '考试任务', value: 29.68 },
          { name: '老师任务', value: 26.61 },
          { name: '复盘任务', value: 10.32 }
        ]
      }]
    },
    sourceStack: {
      animation: false,
      tooltip,
      legend: { top: 0, right: 0, ...legendCommon(t) },
      grid: { left: 40, right: 20, top: 40, bottom: 24 },
      xAxis: axisX(['直播答疑', '家校展示', '会员推荐', '续费']),
      yAxis: axisY(),
      series: [
        { name: '线上', type: 'bar', stack: 'all', data: [1700, 1100, 900, 0], itemStyle: { color: t.primary } },
        { name: '线下', type: 'bar', stack: 'all', data: [370, 740, 750, 640], itemStyle: { color: t.amber } }
      ]
    },
    monthTrend: {
      animation: false,
      tooltip,
      legend: { top: 0, right: 0, ...legendCommon(t) },
      grid: { left: 40, right: 20, top: 38, bottom: 24 },
      xAxis: axisX(['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月']),
      yAxis: axisY(),
      series: [
        { name: '作业量', type: 'line', smooth: true, data: [280, 360, 600, 650, 760, 770, 930, 1000, 1180, 1200, 1280, 1400], color: t.primary, areaStyle: { opacity: 0.12 } },
        { name: '考试量', type: 'line', smooth: true, data: [120, 170, 320, 340, 390, 390, 470, 500, 600, 610, 650, 710], color: t.sky, areaStyle: { opacity: 0.12 } }
      ]
    },
    yearCompare: {
      animation: false,
      tooltip,
      legend: { top: 0, right: 0, ...legendCommon(t) },
      grid: { left: 40, right: 20, top: 38, bottom: 24 },
      xAxis: axisX(['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月']),
      yAxis: axisY(),
      series: [
        { name: '上年任务', type: 'bar', data: [220, 300, 480, 420, 620, 720, 840, 900, 860, 1000, 1080, 1200], itemStyle: { color: t.slate } },
        { name: '本年任务', type: 'bar', data: [260, 340, 580, 640, 740, 770, 920, 990, 1200, 1220, 1300, 1380], itemStyle: { color: t.primary } }
      ]
    }
  }
}

function applyChartTheme() {
  if (!schoolBarChart) return
  const options = buildOptions(readChartTheme())
  schoolBarChart.setOption(options.schoolBar, true)
  channelBarChart.setOption(options.channelBar, true)
  typePieChart.setOption(options.typePie, true)
  sourceStackChart.setOption(options.sourceStack, true)
  monthTrendChart.setOption(options.monthTrend, true)
  yearCompareChart.setOption(options.yearCompare, true)
}

function scheduleApplyTheme() {
  cancelAnimationFrame(themeFrame)
  themeFrame = requestAnimationFrame(applyChartTheme)
}

function initCharts() {
  schoolBarChart = echarts.init(schoolBarRef.value)
  channelBarChart = echarts.init(channelBarRef.value)
  typePieChart = echarts.init(typePieRef.value)
  sourceStackChart = echarts.init(sourceStackRef.value)
  monthTrendChart = echarts.init(monthTrendRef.value)
  yearCompareChart = echarts.init(yearCompareRef.value)
  applyChartTheme()
}

function resizeCharts() {
  ;[schoolBarChart, channelBarChart, typePieChart, sourceStackChart, monthTrendChart, yearCompareChart].forEach((chart) => {
    if (chart) chart.resize()
  })
}

onMounted(() => {
  initCharts()
  window.addEventListener('resize', resizeCharts)
  // 主控端 Navbar 切换深夜/浅色时只是给 <html> 加删 dark 类，这里同步重绘图表配色
  themeObserver = new MutationObserver(scheduleApplyTheme)
  themeObserver.observe(document.documentElement, { attributes: true, attributeFilter: ['class'] })
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', resizeCharts)
  if (themeObserver) {
    themeObserver.disconnect()
    themeObserver = null
  }
  cancelAnimationFrame(themeFrame)
  ;[schoolBarChart, channelBarChart, typePieChart, sourceStackChart, monthTrendChart, yearCompareChart].forEach((chart) => {
    if (chart) chart.dispose()
  })
  schoolBarChart = channelBarChart = typePieChart = sourceStackChart = monthTrendChart = yearCompareChart = null
})
</script>

<style scoped>
.edu-screen {
  --sc-tone-1: #1f5fbf;
  --sc-tone-2: #0e7490;
  --sc-tone-3: #15803d;
  --sc-tone-4: #b45309;
  --sc-slate: #94a3b8;
  position: relative;
  min-height: calc(100vh - 84px);
  padding: 16px;
  box-sizing: border-box;
  overflow: hidden;
  background: var(--pad-bg);
  color: var(--pad-text-main);
}

html.dark .edu-screen {
  --sc-tone-1: #5b8dee;
  --sc-tone-2: #38a3b8;
  --sc-tone-3: #2a9d6a;
  --sc-tone-4: #d97706;
  --sc-slate: #64748b;
}

.screen-content {
  position: relative;
  z-index: 1;
}

.screen-header {
  text-align: center;
  margin-bottom: 14px;
}

.screen-header h1 {
  margin: 0;
  font-size: 32px;
  font-weight: 700;
  color: var(--pad-title);
  letter-spacing: 1px;
}

.screen-header p {
  margin: 6px 0 0;
  color: var(--pad-text-sub);
}

.metric-row {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 12px;
}

.metric-card {
  position: relative;
  overflow: hidden;
  border-radius: var(--pad-radius-lg);
  padding: 18px 20px 18px 24px;
  min-height: 92px;
  box-sizing: border-box;
  background: var(--pad-card-bg);
  border: 1px solid var(--pad-card-border);
  box-shadow: var(--pad-shadow-soft);
  color: var(--pad-text-main);
}

.metric-card::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 4px;
  background: var(--metric-tone, var(--pad-primary));
}

.metric-card span {
  font-size: 14px;
  color: var(--pad-text-sub);
}

.metric-card strong {
  display: block;
  margin-top: 10px;
  font-size: 36px;
  line-height: 1;
  color: var(--metric-tone, var(--pad-primary));
}

.metric-primary { --metric-tone: var(--sc-tone-1); }
.metric-sky { --metric-tone: var(--sc-tone-2); }
.metric-green { --metric-tone: var(--sc-tone-3); }
.metric-amber { --metric-tone: var(--sc-tone-4); }

.screen-grid {
  display: grid;
  grid-template-columns: 1.2fr 1.2fr 1fr;
  grid-template-rows: 248px 248px 248px;
  gap: 12px;
}

.panel {
  border-radius: var(--pad-radius-lg);
}

:deep(.panel.el-card) {
  --el-card-bg-color: var(--pad-panel-bg);
  background: var(--pad-panel-bg);
  border: 1px solid var(--pad-card-border);
  box-shadow: var(--pad-shadow-soft);
  color: var(--pad-text-main);
}

.panel-a { grid-column: 1; grid-row: 1; }
.panel-b { grid-column: 2; grid-row: 1; }
.panel-c { grid-column: 3; grid-row: 1; }
.panel-d { grid-column: 3; grid-row: 2; }
.panel-e { grid-column: 2; grid-row: 2 / 4; }
.panel-f { grid-column: 3; grid-row: 3; }
.panel-g { grid-column: 1; grid-row: 2 / 4; }
.chart-box {
  height: 180px;
}

:deep(.panel.el-card .el-card__header) {
  padding: 12px 14px;
  font-size: 16px;
  font-weight: 700;
  color: var(--pad-title);
  border-bottom: 1px solid var(--pad-border-soft);
}

:deep(.panel.el-card .el-card__body) {
  padding: 8px 12px 12px;
}

:deep(.panel .el-table) {
  --el-table-bg-color: var(--pad-panel-bg);
  --el-table-tr-bg-color: var(--pad-panel-bg);
  --el-table-header-bg-color: var(--pad-table-head-bg);
  --el-table-row-hover-bg-color: var(--pad-table-hover);
  --el-table-text-color: var(--pad-text-main);
  --el-table-header-text-color: var(--pad-text-main);
  --el-table-border-color: var(--pad-border-soft);
  --el-table-expanded-cell-bg-color: var(--pad-panel-bg);
  background: transparent;
}

@media (max-width: 1400px) {
  .screen-grid {
    grid-template-columns: 1fr 1fr;
    grid-template-rows: auto;
  }
  .panel-a,
  .panel-b,
  .panel-c,
  .panel-d,
  .panel-e,
  .panel-f,
  .panel-g {
    grid-column: auto;
    grid-row: auto;
    width: auto;
    justify-self: stretch;
  }
}

@media (max-width: 900px) {
  .metric-row {
    grid-template-columns: 1fr 1fr;
  }
  .screen-grid {
    grid-template-columns: 1fr;
  }
  .screen-header h1 {
    font-size: 24px;
  }
  .metric-card strong {
    font-size: 28px;
  }
}
</style>
