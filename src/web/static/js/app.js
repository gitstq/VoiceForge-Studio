/**
 * VoiceForge Studio - Main Application JavaScript
 */

// State
const state = {
    voices: [],
    filteredVoices: [],
    history: [],
    currentAudioUrl: null,
    isSynthesizing: false,
};

// DOM Elements
const elements = {
    textInput: document.getElementById('textInput'),
    charCount: document.getElementById('charCount'),
    estDuration: document.getElementById('estDuration'),
    engineSelect: document.getElementById('engineSelect'),
    voiceSelect: document.getElementById('voiceSelect'),
    langFilter: document.getElementById('langFilter'),
    rateRange: document.getElementById('rateRange'),
    rateValue: document.getElementById('rateValue'),
    pitchRange: document.getElementById('pitchRange'),
    pitchValue: document.getElementById('pitchValue'),
    volumeRange: document.getElementById('volumeRange'),
    volumeValue: document.getElementById('volumeValue'),
    formatSelect: document.getElementById('formatSelect'),
    ssmlMode: document.getElementById('ssmlMode'),
    autoSplit: document.getElementById('autoSplit'),
    audioPlayer: document.getElementById('audioPlayer'),
    audioPlayerSection: document.getElementById('audioPlayerSection'),
    emptyState: document.getElementById('emptyState'),
    statusBar: document.getElementById('statusBar'),
    resultInfo: document.getElementById('resultInfo'),
    historyList: document.getElementById('historyList'),
    voiceModal: document.getElementById('voiceModal'),
    voiceList: document.getElementById('voiceList'),
    voiceSearch: document.getElementById('voiceSearch'),
    btnSynthesize: document.getElementById('btnSynthesize'),
    btnPreview: document.getElementById('btnPreview'),
    btnStop: document.getElementById('btnStop'),
};

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadVoicesForEngine();
    setupEventListeners();
});

function setupEventListeners() {
    elements.textInput.addEventListener('input', updateCharCount);
    elements.engineSelect.addEventListener('change', loadVoicesForEngine);

    elements.audioPlayer.addEventListener('ended', () => {
        elements.btnStop.style.display = 'none';
    });
}

// Character count and duration estimation
function updateCharCount() {
    const text = elements.textInput.value;
    const charCount = text.length;
    elements.charCount.textContent = charCount.toLocaleString();

    // Estimate duration (avg 5 chars/sec for Chinese, 15 chars/sec for English)
    const chineseChars = (text.match(/[\u4e00-\u9fff]/g) || []).length;
    const otherChars = charCount - chineseChars;
    const duration = (chineseChars / 5 + otherChars / 15).toFixed(1);
    elements.estDuration.textContent = duration;
}

// Voice management
async function loadVoicesForEngine() {
    const engine = elements.engineSelect.value;
    setStatus('loading', '正在加载语音列表...');

    try {
        const resp = await fetch(`/api/voices?engine=${engine}`);
        const data = await resp.json();

        if (data.success) {
            state.voices = data.voices;
            state.filteredVoices = data.voices;
            populateVoiceSelect(data.voices);
            setStatus('success', `已加载 ${data.count} 个语音`);
        } else {
            setStatus('error', `加载失败: ${data.error}`);
        }
    } catch (e) {
        setStatus('error', `网络错误: ${e.message}`);
    }
}

function populateVoiceSelect(voices) {
    const lang = elements.langFilter.value;
    const filtered = lang
        ? voices.filter(v => v.language_code && v.language_code.toLowerCase().startsWith(lang))
        : voices;

    state.filteredVoices = filtered;

    elements.voiceSelect.innerHTML = '<option value="">默认语音</option>';
    filtered.forEach(v => {
        const opt = document.createElement('option');
        opt.value = v.id || v.name;
        opt.textContent = `${v.name} (${v.language})`;
        elements.voiceSelect.appendChild(opt);
    });
}

function filterVoices() {
    populateVoiceSelect(state.voices);
}

// Load voices modal
async function loadVoices() {
    const engine = elements.engineSelect.value;
    setStatus('loading', '正在获取完整语音列表...');

    try {
        const resp = await fetch(`/api/voices?engine=${engine}`);
        const data = await resp.json();

        if (data.success) {
            state.voices = data.voices;
            renderVoiceList(data.voices);
            elements.voiceModal.style.display = 'flex';
            setStatus('success', `共 ${data.count} 个语音`);
        }
    } catch (e) {
        setStatus('error', `加载失败: ${e.message}`);
    }
}

function renderVoiceList(voices) {
    elements.voiceList.innerHTML = '';
    voices.forEach(v => {
        const div = document.createElement('div');
        div.className = 'voice-item';
        div.innerHTML = `
            <span class="voice-item-name">${v.name}</span>
            <span class="voice-item-lang">${v.language}</span>
            <span class="voice-item-gender">${v.gender || '-'}</span>
        `;
        div.addEventListener('click', () => {
            elements.voiceSelect.value = v.id || v.name;
            closeVoiceModal();
        });
        elements.voiceList.appendChild(div);
    });
}

function searchVoices() {
    const query = elements.voiceSearch.value.toLowerCase();
    const filtered = state.voices.filter(v =>
        v.name.toLowerCase().includes(query) ||
        v.language.toLowerCase().includes(query)
    );
    renderVoiceList(filtered);
}

function closeVoiceModal() {
    elements.voiceModal.style.display = 'none';
}

// Rate / Pitch / Volume
function updateRate() {
    const val = elements.rateRange.value;
    elements.rateValue.textContent = `${val >= 0 ? '+' : ''}${val}%`;
}

function updatePitch() {
    const val = elements.pitchRange.value;
    elements.pitchValue.textContent = `${val >= 0 ? '+' : ''}${val}Hz`;
}

function updateVolume() {
    const val = elements.volumeRange.value;
    elements.volumeValue.textContent = `${val}%`;
}

// Synthesize
async function synthesizeAudio() {
    const text = elements.textInput.value.trim();
    if (!text) {
        setStatus('error', '请输入要合成的文本');
        return;
    }

    const rate = `${elements.rateRange.value >= 0 ? '+' : ''}${elements.rateRange.value}%`;
    const pitch = `${elements.pitchRange.value >= 0 ? '+' : ''}${elements.pitchRange.value}Hz`;
    const volume = elements.volumeRange.value / 100;

    const payload = {
        text,
        engine: elements.engineSelect.value,
        voice: elements.voiceSelect.value,
        rate,
        pitch,
        volume,
        format: elements.formatSelect.value,
        ssml: elements.ssmlMode.checked,
    };

    setSynthesizing(true);
    setStatus('loading', '<span class="spinner"></span> 正在合成语音...');

    try {
        const resp = await fetch('/api/synthesize', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload),
        });

        const data = await resp.json();

        if (data.success) {
            const audioUrl = `/api/download/${data.filename}`;
            elements.audioPlayer.src = audioUrl;
            elements.audioPlayerSection.style.display = 'block';
            elements.emptyState.style.display = 'none';
            elements.resultInfo.textContent = `${(data.size / 1024).toFixed(1)} KB | ${data.format.toUpperCase()}`;

            addToHistory(text, data.filename, data.size, data.format);
            setStatus('success', '✅ 合成完成！');
            elements.audioPlayer.play();
        } else {
            setStatus('error', `❌ 合成失败: ${data.error}`);
        }
    } catch (e) {
        setStatus('error', `❌ 网络错误: ${e.message}`);
    } finally {
        setSynthesizing(false);
    }
}

// Preview
async function previewAudio() {
    const text = elements.textInput.value.trim().substring(0, 500);
    if (!text) {
        setStatus('error', '请输入要预览的文本');
        return;
    }

    setStatus('loading', '<span class="spinner"></span> 正在预览...');

    try {
        const resp = await fetch('/api/preview', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                text,
                engine: elements.engineSelect.value,
                voice: elements.voiceSelect.value,
            }),
        });

        if (resp.ok) {
            const blob = await resp.blob();
            const url = URL.createObjectURL(blob);
            elements.audioPlayer.src = url;
            elements.audioPlayerSection.style.display = 'block';
            elements.emptyState.style.display = 'none';
            elements.audioPlayer.play();
            setStatus('success', '✅ 预览播放中...');
        } else {
            const data = await resp.json();
            setStatus('error', `❌ 预览失败: ${data.error}`);
        }
    } catch (e) {
        setStatus('error', `❌ 网络错误: ${e.message}`);
    }
}

// Stop
function stopAudio() {
    elements.audioPlayer.pause();
    elements.audioPlayer.currentTime = 0;
    elements.btnStop.style.display = 'none';
    setStatus('', '');
}

// Download
function downloadAudio() {
    const src = elements.audioPlayer.src;
    if (src) {
        const a = document.createElement('a');
        a.href = src;
        a.download = `voiceforge_${Date.now()}.mp3`;
        a.click();
    }
}

// Clear result
function clearResult() {
    elements.audioPlayer.src = '';
    elements.audioPlayerSection.style.display = 'none';
    elements.emptyState.style.display = 'flex';
    elements.resultInfo.textContent = '';
    setStatus('', '');
}

// History
function addToHistory(text, filename, size, format) {
    const item = {
        text: text.substring(0, 50),
        filename,
        size,
        format,
        time: new Date().toLocaleTimeString(),
    };
    state.history.unshift(item);
    if (state.history.length > 20) state.history.pop();
    renderHistory();
}

function renderHistory() {
    if (state.history.length === 0) {
        elements.historyList.innerHTML = '<p class="history-empty">暂无合成记录</p>';
        return;
    }

    elements.historyList.innerHTML = state.history.map((item, i) => `
        <div class="history-item" onclick="playHistory(${i})">
            <span class="history-item-text" title="${item.text}">${item.text}</span>
            <span class="history-item-info">${item.time} | ${(item.size / 1024).toFixed(1)}KB</span>
        </div>
    `).join('');
}

function playHistory(index) {
    const item = state.history[index];
    elements.audioPlayer.src = `/api/download/${item.filename}`;
    elements.audioPlayerSection.style.display = 'block';
    elements.emptyState.style.display = 'none';
    elements.audioPlayer.play();
}

// UI Helpers
function setStatus(type, message) {
    elements.statusBar.className = `status-bar ${type}`;
    elements.statusBar.innerHTML = message;
}

function setSynthesizing(value) {
    state.isSynthesizing = value;
    elements.btnSynthesize.disabled = value;
    elements.btnPreview.disabled = value;
    if (value) {
        elements.btnStop.style.display = 'inline-flex';
    }
}

// Close modal on outside click
elements.voiceModal.addEventListener('click', (e) => {
    if (e.target === elements.voiceModal) {
        closeVoiceModal();
    }
});

// Keyboard shortcuts
document.addEventListener('keydown', (e) => {
    if (e.ctrlKey && e.key === 'Enter') {
        e.preventDefault();
        synthesizeAudio();
    }
    if (e.key === 'Escape') {
        closeVoiceModal();
        stopAudio();
    }
});
