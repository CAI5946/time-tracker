// 前端逻辑：状态管理、图表渲染、事件绑定

const $ = (sel) => document.querySelector(sel);
const statusDot = $('#statusDot');
const statusText = $('#statusText');
const btnStart = $('#btnStart');
const btnStop = $('#btnStop');
const btnRefresh = $('#btnRefresh');
const dateInput = $('#dateInput');
const btnPrev = $('#btnPrev');
const btnNext = $('#btnNext');
const btnToday = $('#btnToday');
const chartContainer = $('#chartContainer');
const totalTime = $('#totalTime');
const appCount = $('#appCount');
const actionMessage = $('#actionMessage');
const chkAutoStart = $('#chkAutoStart');

// 按钮淡入淡出切换
function showButton(btn) {
    btn.classList.add('active');
    btn.disabled = false;
}

function hideButton(btn) {
    btn.classList.remove('active');
    btn.disabled = true;
}

let currentDate = todayStr();
let initialized = false;
let statusTimerId = null;

// ---- 工具函数 ----

function todayStr() {
    return formatLocalDate(new Date());
}

function formatLocalDate(date) {
    const y = date.getFullYear();
    const m = String(date.getMonth() + 1).padStart(2, '0');
    const d = String(date.getDate()).padStart(2, '0');
    return `${y}-${m}-${d}`;
}

function parseLocalDate(dateStr) {
    const [y, m, d] = dateStr.split('-').map(Number);
    return new Date(y, m - 1, d);
}

function clampReportDate(dateStr) {
    const today = todayStr();
    if (!dateStr || dateStr > today) return today;
    return dateStr;
}

function formatDuration(seconds) {
    if (seconds <= 0) return '0秒';
    const h = Math.floor(seconds / 3600);
    const m = Math.floor((seconds % 3600) / 60);
    const s = seconds % 60;
    const parts = [];
    if (h) parts.push(`${h}小时`);
    if (m) parts.push(`${m}分钟`);
    if (s || parts.length === 0) parts.push(`${s}秒`);
    return parts.join(' ');
}

function formatPreciseDuration(seconds) {
    const h = Math.floor(seconds / 3600);
    const m = Math.floor((seconds % 3600) / 60);
    const s = seconds % 60;
    const parts = [];
    if (h) parts.push(`${h}小时`);
    if (m) parts.push(`${m}分钟`);
    if (s || parts.length === 0) parts.push(`${s}秒`);
    return parts.join(' ');
}

function shiftDate(dateStr, days) {
    const d = parseLocalDate(dateStr);
    d.setDate(d.getDate() + days);
    return formatLocalDate(d);
}

function getApi() {
    if (!window.pywebview || !window.pywebview.api) {
        throw new Error('GUI bridge is not ready');
    }
    return window.pywebview.api;
}

function setMessage(text, type = '') {
    actionMessage.textContent = text;
    actionMessage.className = `action-message ${type}`.trim();
}

function setControlsBusy(busy) {
    btnRefresh.disabled = busy;
    btnPrev.disabled = busy;
    btnNext.disabled = busy || currentDate >= todayStr();
    btnToday.disabled = busy || currentDate === todayStr();
    chkAutoStart.disabled = busy;
}

function updateDateControls() {
    const today = todayStr();
    dateInput.max = today;
    btnNext.disabled = currentDate >= today;
    btnToday.disabled = currentDate === today;
}

function startStatusPolling() {
    if (!statusTimerId) {
        statusTimerId = setInterval(refreshStatus, 15000);
    }
}

// ---- 状态更新 ----

async function refreshStatus() {
    try {
        const resp = await getApi().get_status();
        const running = resp.running;
        statusDot.className = 'dot ' + (running ? 'running' : 'stopped');
        statusText.textContent = running ? '运行中' : '已停止';
        if (running) {
            hideButton(btnStart);
            showButton(btnStop);
        } else {
            hideButton(btnStop);
            showButton(btnStart);
        }
        return true;
    } catch (e) {
        statusDot.className = 'dot error';
        statusText.textContent = '状态检测失败';
        hideButton(btnStart);
        hideButton(btnStop);
        return false;
    }
}

// ---- 启停控制 ----

btnStart.addEventListener('click', async () => {
    setControlsBusy(true);
    btnStart.disabled = true;
    setMessage('正在启动采集...');
    try {
        const resp = await getApi().start();
        if (resp.ok) {
            setMessage(resp.message || '已启动', 'success');
            await refreshStatus();
            await refreshReport(false);
        } else {
            setMessage(`启动失败：${resp.message}`, 'error');
            btnStart.disabled = false;
        }
    } catch (e) {
        setMessage('启动失败：窗口桥接不可用', 'error');
        btnStart.disabled = false;
    } finally {
        setControlsBusy(false);
    }
});

btnStop.addEventListener('click', async () => {
    setControlsBusy(true);
    btnStop.disabled = true;
    setMessage('正在停止采集...');
    try {
        const resp = await getApi().stop();
        if (resp.ok) {
            setMessage(resp.message || '已停止', 'success');
            await refreshStatus();
            await refreshReport(false);
        } else {
            setMessage(`停止失败：${resp.message}`, 'error');
            btnStop.disabled = false;
        }
    } catch (e) {
        setMessage('停止失败：窗口桥接不可用', 'error');
        btnStop.disabled = false;
    } finally {
        setControlsBusy(false);
    }
});

btnRefresh.addEventListener('click', async () => {
    setControlsBusy(true);
    setMessage('正在刷新...');
    try {
        const statusOk = await refreshStatus();
        const reportOk = await refreshReport();
        if (statusOk && reportOk) {
            setMessage('已刷新', 'success');
        } else {
            setMessage('刷新失败：无法连接本地服务', 'error');
        }
    } finally {
        setControlsBusy(false);
    }
});

// ---- 日期切换 ----

function setDate(d) {
    currentDate = clampReportDate(d);
    dateInput.value = currentDate;
    updateDateControls();
    refreshReport();
}

dateInput.addEventListener('change', () => {
    setDate(dateInput.value || todayStr());
});

btnPrev.addEventListener('click', () => setDate(shiftDate(currentDate, -1)));
btnNext.addEventListener('click', () => setDate(shiftDate(currentDate, 1)));
btnToday.addEventListener('click', () => setDate(todayStr()));

// ---- 报告渲染 ----

async function refreshReport(showLoading = true) {
    if (showLoading) renderLoadingState();
    try {
        const data = await getApi().get_report(currentDate);
        renderChart(data);
        return !data.error;
    } catch (e) {
        renderErrorState('加载失败', '无法读取报告数据');
        return false;
    }
}

function renderChart(data) {
    if (data.error) {
        renderErrorState('加载失败', data.error);
        return;
    }

    if (!data.items || data.items.length === 0) {
        chartContainer.innerHTML = `
            <div class="empty-state">
                <strong>暂无记录</strong>
                <span>点击上方「启动」按钮开始记录应用使用时间</span>
            </div>`;
        totalTime.textContent = '0秒';
        appCount.textContent = '0';
        return;
    }

    const items = [...data.items].sort((a, b) => b.seconds - a.seconds);
    const maxSeconds = Math.max(...items.map(i => i.seconds)) || 1;
    totalTime.textContent = formatDuration(data.total_seconds);
    appCount.textContent = String(items.length);

    let html = '';
    for (const [index, item] of items.entries()) {
        const pct = (item.seconds / maxSeconds * 100).toFixed(1);
        const dur = formatDuration(item.seconds);
        const tip = `${item.app}: ${formatPreciseDuration(item.seconds)}`;
        const rank = String(index + 1).padStart(2, '0');
        html += `
            <div class="chart-row" data-tip="${escapeHtml(tip)}">
                <div class="chart-name" title="${escapeHtml(item.app)}">
                    <span class="rank">${rank}</span>
                    <span class="app-name">${escapeHtml(item.app)}</span>
                </div>
                <div class="chart-bar-wrapper" aria-label="${escapeHtml(item.app)} ${escapeHtml(dur)}">
                    <div class="chart-bar" style="width: 0%" data-pct="${pct}"></div>
                </div>
                <div class="chart-duration">${dur}</div>
            </div>`;
    }
    chartContainer.innerHTML = html;

    // 利用 requestAnimationFrame 确保在浏览器更新 DOM 后再触发宽度生长动画
    requestAnimationFrame(() => {
        setTimeout(() => {
            const bars = chartContainer.querySelectorAll('.chart-bar');
            bars.forEach(bar => {
                const pct = bar.getAttribute('data-pct');
                bar.style.width = `${pct}%`;
            });
        }, 50);
    });
}

function renderLoadingState() {
    chartContainer.innerHTML = `
        <div class="loading-state">
            <strong>正在读取报告</strong>
            <span>请稍候</span>
        </div>`;
}

function renderErrorState(title, detail) {
    chartContainer.innerHTML = `
        <div class="error-state">
            <strong>${escapeHtml(title)}</strong>
            <span>${escapeHtml(detail)}</span>
        </div>`;
    totalTime.textContent = '--';
    appCount.textContent = '0';
}

function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}

// ---- 初始化 ----

window.addEventListener('pywebviewready', async () => {
    initialized = true;
    dateInput.value = currentDate;
    updateDateControls();

    // 初始化开机自启开关状态
    try {
        const autostart = await getApi().is_autostart_enabled();
        chkAutoStart.checked = autostart;
    } catch (e) {
        console.error('无法读取自启动状态', e);
    }

    setMessage('正在连接本地服务...');
    const statusOk = await refreshStatus();
    const reportOk = await refreshReport();
    setMessage(statusOk && reportOk ? '准备就绪' : '本地服务连接异常', statusOk && reportOk ? '' : 'error');
    startStatusPolling();
});

chkAutoStart.addEventListener('change', async () => {
    chkAutoStart.disabled = true;
    try {
        const res = await getApi().set_autostart(chkAutoStart.checked);
        if (!res.ok) {
            setMessage(`设置自启动失败: ${res.message || '未知错误'}`, 'error');
            chkAutoStart.checked = !chkAutoStart.checked;
        } else {
            setMessage(chkAutoStart.checked ? '已开启开机自启' : '已关闭开机自启', 'success');
        }
    } catch (e) {
        setMessage('无法连接自启动设置接口', 'error');
        chkAutoStart.checked = !chkAutoStart.checked;
    } finally {
        chkAutoStart.disabled = false;
    }
});

document.addEventListener('DOMContentLoaded', () => {
    dateInput.value = currentDate;
    updateDateControls();
    renderLoadingState();
    window.setTimeout(() => {
        if (!initialized) {
            statusDot.className = 'dot stopped';
            statusText.textContent = '等待 GUI';
            setMessage('等待桌面窗口连接...');
        }
    }, 1200);
});

// ---- 键盘快捷键 ----

document.addEventListener('keydown', (e) => {
    // 焦点在输入框时不拦截
    if (e.target.tagName === 'INPUT') return;

    if (e.code === 'Space') {
        e.preventDefault();
        if (!btnStart.disabled && btnStart.classList.contains('active')) {
            btnStart.click();
        } else if (!btnStop.disabled && btnStop.classList.contains('active')) {
            btnStop.click();
        }
    } else if (e.code === 'ArrowLeft') {
        e.preventDefault();
        if (!btnPrev.disabled) btnPrev.click();
    } else if (e.code === 'ArrowRight') {
        e.preventDefault();
        if (!btnNext.disabled) btnNext.click();
    } else if (e.code === 'KeyT') {
        e.preventDefault();
        if (!btnToday.disabled) btnToday.click();
    }
});
