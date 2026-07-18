/**
 * SmartPath SPA Application Controller
 * Handles SPA navigation, API requests, and fallback local simulation engine.
 */

class SmartPathApp {
  constructor() {
    this.apiBaseUrl = window.location.origin.includes('localhost') ? window.location.origin : 'http://localhost:8000';
    this.useSimulationMode = false;
    this.token = localStorage.getItem('smartpath_token');
    this.currentUser = null;
    
    // UI State
    this.currentScreen = 'auth';
    this.activeMaterial = null;
    this.activeSubChapters = [];
    this.currentSubChapterIdx = 0;
    
    // Quiz State
    this.quizSessionId = null;
    this.currentQuestion = null;
    this.selectedOption = null;
    this.quizHistory = [];
    this.totalQuestions = 0;
  }

  init() {
    this.checkBackendConnection().then(() => {
      if (this.token) {
        this.fetchProfile().then(() => {
          this.navigateTo('materials');
        }).catch(() => {
          this.logout();
        });
      } else {
        this.navigateTo('auth');
      }
    });

    // Event listener for auth form enter key
    document.getElementById('auth-username').focus();
  }

  async checkBackendConnection() {
    try {
      const response = await fetch(`${this.apiBaseUrl}/api/user/me`, {
        headers: { 'Authorization': `Bearer ${this.token}` }
      });
      // If we reach the backend (even if unauthorized 401), we use it
      if (response.status === 401 || response.ok) {
        this.useSimulationMode = false;
        document.getElementById('sim-badge').style.display = 'none';
        console.log("Connected to FastAPI Backend.");
      } else {
        throw new Error("Backend response error");
      }
    } catch (e) {
      this.useSimulationMode = true;
      document.getElementById('sim-badge').style.display = 'flex';
      console.warn("Backend not running. Activated Local Browser Simulation Mode.");
      this.localDb.init();
    }
  }

  // Wrapper for all API requests
  async apiCall(endpoint, method = 'GET', body = null) {
    if (this.useSimulationMode) {
      return this.localDb.simulateCall(endpoint, method, body, this.token);
    }

    const headers = {
      'Content-Type': 'application/json'
    };
    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`;
    }

    const options = { method, headers };
    if (body) {
      options.body = JSON.stringify(body);
    }

    try {
      const response = await fetch(`${this.apiBaseUrl}${endpoint}`, options);
      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.detail || 'Terjadi kesalahan sistem.');
      }
      return await response.json();
    } catch (e) {
      // If a network connection error happens, fallback to simulation mode
      if (e instanceof TypeError && e.message.includes('fetch')) {
        this.useSimulationMode = true;
        document.getElementById('sim-badge').style.display = 'flex';
        this.showToast("Koneksi server terputus. Beralih ke Mode Simulasi.", "warning");
        this.localDb.init();
        return this.localDb.simulateCall(endpoint, method, body, this.token);
      }
      throw e;
    }
  }

  // --- UI NAVIGATION & ROUTING ---

  navigateTo(screenId) {
    if (!this.currentUser && screenId !== 'auth') {
      screenId = 'auth';
    }

    // Hide all screens
    const screens = document.querySelectorAll('.screen');
    screens.forEach(s => s.classList.remove('active'));

    // Show target screen
    const targetScreen = document.getElementById(`screen-${screenId}`);
    if (targetScreen) {
      targetScreen.classList.add('active');
    }
    this.currentScreen = screenId;

    // Update Sidebar Navigation highlights
    const navItems = document.querySelectorAll('.sidebar-nav .nav-item');
    navItems.forEach(n => n.classList.remove('active'));
    
    const activeNav = document.getElementById(`nav-${screenId}`);
    if (activeNav) {
      activeNav.classList.add('active');
    }

    // Toggle Sidebar display
    const sidebar = document.getElementById('app-sidebar');
    if (screenId === 'auth') {
      sidebar.style.display = 'none';
    } else {
      sidebar.style.display = 'flex';
      
      // Load screen specific data
      if (screenId === 'materials') {
        this.loadMaterials();
      } else if (screenId === 'competency') {
        this.loadCompetency();
      } else if (screenId === 'teacher') {
        this.loadTeacherDashboard();
      }
    }
  }

  // --- AUTHENTICATION ---

  toggleAuthMode() {
    const isRegister = document.getElementById('auth-btn').innerText === 'Daftar';
    const title = document.querySelector('.auth-card h2');
    const subtitle = document.getElementById('auth-subtitle');
    const button = document.getElementById('auth-btn');
    const switchLink = document.getElementById('auth-switch-link');
    const roleGroup = document.getElementById('role-group');

    if (isRegister) {
      title.innerText = 'SmartPath';
      subtitle.innerText = 'Masuk ke Platform Pembelajaran Adaptif';
      button.innerText = 'Masuk';
      switchLink.innerText = 'Belum punya akun? Registrasi di sini';
      roleGroup.style.display = 'none';
    } else {
      title.innerText = 'Registrasi Akun';
      subtitle.innerText = 'Buat akun SmartPath baru Anda';
      button.innerText = 'Daftar';
      switchLink.innerText = 'Sudah punya akun? Masuk di sini';
      roleGroup.style.display = 'block';
    }
  }

  async handleAuthSubmit(e) {
    e.preventDefault();
    const username = document.getElementById('auth-username').value;
    const password = document.getElementById('auth-password').value;
    const isRegister = document.getElementById('auth-btn').innerText === 'Daftar';

    this.showLoader(true);
    try {
      if (isRegister) {
        const role = document.querySelector('input[name="auth-role"]:checked').value;
        await this.apiCall('/api/register', 'POST', { username, password, role });
        this.showToast("Registrasi berhasil! Silakan masuk.", "success");
        this.toggleAuthMode();
      } else {
        const data = await this.apiCall('/api/login', 'POST', { username, password });
        this.token = data.access_token;
        localStorage.setItem('smartpath_token', this.token);
        
        await this.fetchProfile();
        this.showToast(`Selamat datang kembali, ${username}!`, "success");
        this.navigateTo('materials');
      }
    } catch (err) {
      this.showToast(err.message, "danger");
    } finally {
      this.showLoader(false);
    }
  }

  async fetchProfile() {
    try {
      const user = await this.apiCall('/api/user/me');
      this.currentUser = user;
      
      // Update UI Profile info
      document.getElementById('profile-username').innerText = user.username;
      document.getElementById('profile-role').innerText = user.role === 'teacher' ? 'Pengajar' : 'Pelajar';
      document.getElementById('avatar-initials').innerText = user.username.substring(0, 2).toUpperCase();
      
      // Toggle teacher link visibility
      const teacherNav = document.getElementById('nav-teacher');
      const competencyNav = document.getElementById('nav-competency');
      if (user.role === 'teacher') {
        teacherNav.style.display = 'flex';
        competencyNav.style.display = 'none';
      } else {
        teacherNav.style.display = 'none';
        competencyNav.style.display = 'flex';
      }
    } catch (err) {
      throw err;
    }
  }

  logout() {
    this.token = null;
    this.currentUser = null;
    localStorage.removeItem('smartpath_token');
    
    // Clear forms
    document.getElementById('auth-username').value = '';
    document.getElementById('auth-password').value = '';
    
    this.navigateTo('auth');
    this.showToast("Berhasil keluar dari akun.", "success");
  }

  // --- MATERIALS ---

  async loadMaterials() {
    this.showLoader(true);
    try {
      const list = await this.apiCall('/api/materials');
      const container = document.getElementById('materials-container');
      container.innerHTML = '';

      list.forEach(m => {
        const card = document.createElement('div');
        card.className = `material-card ${m.status === 'locked' ? 'locked' : ''}`;
        
        let badgeClass = 'badge-locked';
        let badgeLabel = 'Terkunci';
        if (m.status === 'unlocked') {
          badgeClass = 'badge-unlocked';
          badgeLabel = 'Terbuka';
        } else if (m.status === 'completed') {
          badgeClass = 'badge-completed';
          badgeLabel = 'Selesai';
        }

        const scoreHTML = m.score !== null ? `<div class="mat-score">Skor Kuis: <strong>${m.score}</strong></div>` : '';
        const actionButtonHTML = m.status !== 'locked' 
          ? `<button class="btn btn-secondary" onclick="app.viewMaterial(${m.id})" style="width: auto; padding: 0.5rem 1rem; font-size: 0.85rem;">Mulai Belajar &rarr;</button>`
          : '<span style="font-size:0.85rem; color: var(--text-muted);">Selesaikan materi sebelumnya</span>';

        card.innerHTML = `
          <div class="mat-header">
            <span class="mat-badge ${badgeClass}">${badgeLabel}</span>
            <div class="mat-order">0${m.order}</div>
          </div>
          <h3 class="mat-title">${m.title}</h3>
          <p class="mat-description">${m.description || ''}</p>
          <div class="mat-footer">
            ${scoreHTML}
            ${actionButtonHTML}
          </div>
        `;
        container.appendChild(card);
      });
    } catch (e) {
      this.showToast(e.message, "danger");
    } finally {
      this.showLoader(false);
    }
  }

  // --- MATERIAL VIEWER ---

  async viewMaterial(materialId) {
    this.showLoader(true);
    try {
      const details = await this.apiCall(`/api/materials/${materialId}`);
      this.activeMaterial = details;
      this.activeSubChapters = details.sub_chapters;
      this.currentSubChapterIdx = 0;

      // Update Header
      document.getElementById('viewer-material-title').innerText = details.title;

      // Render Sub-chapters sidebar
      const scList = document.getElementById('viewer-subchapters-list');
      scList.innerHTML = '';
      details.sub_chapters.forEach((sc, idx) => {
        const item = document.createElement('div');
        item.className = `subchapter-nav-item ${idx === 0 ? 'active' : ''}`;
        item.id = `sc-nav-${sc.id}`;
        item.onclick = () => this.selectSubChapter(idx);
        
        let statusBadge = '';
        if (this.currentUser.role === 'student') {
          const badgeClass = sc.status === 'understood' ? 'indicator-understood' : 'indicator-not_understood';
          const titleTip = sc.status === 'understood' ? 'Sudah dipahami' : 'Remedial: Belum dipahami';
          statusBadge = `<div class="subchapter-indicator ${badgeClass}" title="${titleTip}"></div>`;
        }

        item.innerHTML = `
          <span>${sc.title}</span>
          ${statusBadge}
        `;
        scList.appendChild(item);
      });

      this.renderCurrentSubChapter();
      this.navigateTo('viewer');
    } catch (e) {
      this.showToast(e.message, "danger");
    } finally {
      this.showLoader(false);
    }
  }

  selectSubChapter(idx) {
    // Update active class in sidebar list
    const items = document.querySelectorAll('.subchapter-nav-item');
    items.forEach(it => it.classList.remove('active'));

    const currentSc = this.activeSubChapters[idx];
    const navItem = document.getElementById(`sc-nav-${currentSc.id}`);
    if (navItem) {
      navItem.classList.add('active');
    }

    this.currentSubChapterIdx = idx;
    this.renderCurrentSubChapter();
  }

  renderCurrentSubChapter() {
    const sc = this.activeSubChapters[this.currentSubChapterIdx];
    const body = document.getElementById('viewer-article-body');
    body.innerHTML = sc.content;

    // Manage Buttons
    const prevBtn = document.getElementById('viewer-prev-btn');
    const nextBtn = document.getElementById('viewer-next-btn');
    const finishBtn = document.getElementById('viewer-finish-btn');

    prevBtn.style.display = this.currentSubChapterIdx === 0 ? 'none' : 'block';

    if (this.currentSubChapterIdx === this.activeSubChapters.length - 1) {
      nextBtn.style.display = 'none';
      // If user is student, show "Selesai Membaca & Mulai Kuis"
      // If teacher, show nothing (or just let them browse)
      finishBtn.style.display = this.currentUser.role === 'student' ? 'block' : 'none';
    } else {
      nextBtn.style.display = 'block';
      finishBtn.style.display = 'none';
    }
  }

  navigateSubChapter(direction) {
    const newIdx = this.currentSubChapterIdx + direction;
    if (newIdx >= 0 && newIdx < this.activeSubChapters.length) {
      this.selectSubChapter(newIdx);
    }
  }

  confirmFinishReading() {
    const modal = document.getElementById('quiz-submit-modal');
    document.getElementById('quiz-modal-desc').innerText = `Apakah Anda yakin ingin menyelesaikan membaca materi "${this.activeMaterial.title}" dan memulai sesi kuis adaptif?`;
    modal.classList.add('active');
  }

  closeModal(id) {
    document.getElementById(id).classList.remove('active');
  }

  async executeFinishReading() {
    this.closeModal('quiz-submit-modal');
    this.showLoader(true);
    try {
      const data = await this.apiCall('/api/quiz/start', 'POST', { material_id: this.activeMaterial.id });
      this.quizSessionId = data.session_id;
      this.currentQuestion = data.first_question;
      this.totalQuestions = data.total_questions;
      this.selectedOption = null;
      this.quizHistory = [];

      this.renderCurrentQuestion();
      this.navigateTo('quiz');
    } catch (e) {
      this.showToast(e.message, "danger");
    } finally {
      this.showLoader(false);
    }
  }

  // --- ADAPTIVE QUIZ INTERFACE ---

  renderCurrentQuestion() {
    if (!this.currentQuestion) return;

    // Reset feedback states
    this.quizFeedbackMode = false;
    document.getElementById('quiz-options-container').style.pointerEvents = 'auto';
    const btn = document.getElementById('quiz-submit-btn');
    btn.innerText = "Kirim Jawaban";

    // Update Progress bar
    const progressFill = document.getElementById('quiz-progress');
    const percent = ((this.currentQuestion.question_index - 1) / this.totalQuestions) * 100;
    progressFill.style.width = `${percent}%`;

    // Update question metadata
    document.getElementById('quiz-question-index').innerText = `Soal ${this.currentQuestion.question_index} dari ${this.totalQuestions}`;
    
    const diffBadge = document.getElementById('quiz-difficulty');
    diffBadge.className = 'difficulty-badge';
    
    let diffName = 'Medium';
    if (this.currentQuestion.difficulty === 1) {
      diffBadge.classList.add('difficulty-easy');
      diffName = 'Mudah (Level 1)';
    } else if (this.currentQuestion.difficulty === 2) {
      diffBadge.classList.add('difficulty-medium');
      diffName = 'Sedang (Level 2)';
    } else if (this.currentQuestion.difficulty === 3) {
      diffBadge.classList.add('difficulty-hard');
      diffName = 'Sulit (Level 3)';
    }
    diffBadge.innerText = `Kesulitan: ${diffName}`;

    // Question text
    document.getElementById('quiz-question-text').innerText = this.currentQuestion.question_text;

    // Options list
    const optionsContainer = document.getElementById('quiz-options-container');
    optionsContainer.innerHTML = '';
    
    const choices = [
      { key: 'A', text: this.currentQuestion.option_a },
      { key: 'B', text: this.currentQuestion.option_b },
      { key: 'C', text: this.currentQuestion.option_c },
      { key: 'D', text: this.currentQuestion.option_d }
    ];

    choices.forEach(ch => {
      const card = document.createElement('div');
      card.className = 'quiz-option';
      card.onclick = () => this.selectQuizOption(ch.key, card);
      card.innerHTML = `
        <div class="quiz-option-letter">${ch.key}</div>
        <div class="quiz-option-text">${ch.text}</div>
      `;
      optionsContainer.appendChild(card);
    });

    // Disable submission button until choice selected
    btn.disabled = true;
    this.selectedOption = null;
  }

  selectQuizOption(key, cardElement) {
    if (this.quizFeedbackMode) return;
    
    const cards = document.querySelectorAll('#quiz-options-container .quiz-option');
    cards.forEach(c => c.classList.remove('selected'));
    
    cardElement.classList.add('selected');
    this.selectedOption = key;
    document.getElementById('quiz-submit-btn').disabled = false;
  }

  async handleQuizAnswerSubmit() {
    const btn = document.getElementById('quiz-submit-btn');

    if (this.quizFeedbackMode) {
      // Transition to next question or finish quiz
      if (this.nextStepFinished) {
        this.finishQuizSession();
      } else {
        this.currentQuestion = this.nextQuestionData;
        this.renderCurrentQuestion();
      }
      return;
    }

    if (!this.selectedOption || !this.quizSessionId) return;

    this.showLoader(true);
    try {
      const resp = await this.apiCall('/api/quiz/submit-answer', 'POST', {
        session_id: this.quizSessionId,
        selected_option: this.selectedOption
      });

      this.showLoader(false);
      
      // Enter feedback mode
      this.quizFeedbackMode = true;
      document.getElementById('quiz-options-container').style.pointerEvents = 'none';

      // Highlight options
      const cards = document.querySelectorAll('#quiz-options-container .quiz-option');
      cards.forEach(c => {
        const optionLetter = c.querySelector('.quiz-option-letter').innerText.trim().toUpperCase();
        
        if (optionLetter === resp.correct_option.trim().toUpperCase()) {
          c.classList.remove('selected');
          c.classList.add('correct');
        } else if (optionLetter === this.selectedOption.trim().toUpperCase() && !resp.is_correct) {
          c.classList.remove('selected');
          c.classList.add('incorrect');
        }
      });

      // Save next steps
      this.nextStepFinished = resp.is_finished;
      this.nextQuestionData = resp.next_question;

      // Update button text for progression
      if (resp.is_finished) {
        btn.innerText = "Lihat Hasil Kuis";
      } else {
        btn.innerText = "Soal Berikutnya \u2192";
      }
      btn.disabled = false;

      // Toast feedback
      if (resp.is_correct) {
        this.showToast("Jawaban Anda Benar!", "success");
      } else {
        this.showToast(`Jawaban Salah. Jawaban benar adalah ${resp.correct_option}`, "danger");
      }

    } catch (e) {
      this.showLoader(false);
      this.showToast(e.message, "danger");
    }
  }

  async finishQuizSession() {
    this.showLoader(true);
    try {
      const result = await this.apiCall('/api/quiz/finish', 'POST', { session_id: this.quizSessionId });
      this.quizSessionId = null;

      // Render Results Screen
      const scoreCircle = document.getElementById('result-score-circle');
      scoreCircle.className = 'score-circle';
      scoreCircle.classList.add(result.is_passed ? 'passed' : 'failed');
      
      document.getElementById('result-score-val').innerText = Math.round(result.score);
      
      const title = document.getElementById('result-status-title');
      const desc = document.getElementById('result-status-desc');
      
      if (result.is_passed) {
        title.innerText = 'Selamat! Anda Lulus';
        title.className = 'result-title result-status-passed';
        desc.innerText = `Pemahaman Anda kokoh dengan skor ${result.score}%. Modul materi berikutnya telah terbuka untuk dipelajari.`;
        document.getElementById('result-remedial-box').style.display = 'none';
      } else {
        title.innerText = 'Belum Lulus (Remedial)';
        title.className = 'result-title result-status-failed';
        desc.innerText = `Skor Anda ${result.score}% berada di bawah batas ketuntasan (70%). Modul berikutnya tetap dikunci dan silakan tinjau rekomendasi materi di bawah.`;
        
        // Build remedial lists
        const remedialList = document.getElementById('result-remedial-list');
        remedialList.innerHTML = '';
        
        result.recommendations.forEach(rec => {
          const item = document.createElement('li');
          item.innerHTML = `
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
              <path stroke-linecap="round" stroke-linejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
            Review: <span class="remedial-link" onclick="app.viewMaterial(${rec.material_id})">${rec.title}</span>
          `;
          remedialList.appendChild(item);
        });

        document.getElementById('result-remedial-box').style.display = 'block';
      }

      this.navigateTo('results');
    } catch (e) {
      this.showToast(e.message, "danger");
    } finally {
      this.showLoader(false);
    }
  }

  // --- STUDENT COMPETENCY ---

  async loadCompetency() {
    this.showLoader(true);
    try {
      // In a real API, we can fetch from materials detail recursively or get a flat list
      // Since `/api/materials` doesn't list all sub-chapters details, we fetch for each unlocked material
      const materialsList = await this.apiCall('/api/materials');
      const container = document.getElementById('competency-container');
      container.innerHTML = '';

      let subChaptersFound = false;

      for (const m of materialsList) {
        if (m.status !== 'locked') {
          const detail = await this.apiCall(`/api/materials/${m.id}`);
          detail.sub_chapters.forEach(sc => {
            subChaptersFound = true;
            const card = document.createElement('div');
            card.className = 'competency-card';
            
            const isMastered = sc.status === 'understood';
            const iconClass = isMastered ? 'understood' : 'not_understood';
            const statusText = isMastered ? 'Dikuasai' : 'Belum Dipahami';
            const icon = isMastered 
              ? `<svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>`
              : `<svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" /></svg>`;

            card.innerHTML = `
              <div class="competency-icon ${iconClass}">
                ${icon}
              </div>
              <div class="competency-info">
                <span class="competency-title">${sc.title}</span>
                <span class="competency-desc">${m.title} &bull; ${statusText}</span>
              </div>
            `;
            container.appendChild(card);
          });
        }
      }

      if (!subChaptersFound) {
        container.innerHTML = '<div style="grid-column: 1/-1; text-align: center; color: var(--text-muted); padding: 3rem;">Selesaikan kuis pertama Anda untuk memetakan peta kompetensi.</div>';
      }

    } catch (e) {
      this.showToast(e.message, "danger");
    } finally {
      this.showLoader(false);
    }
  }

  // --- TEACHER DASHBOARD ---

  async loadTeacherDashboard() {
    this.showLoader(true);
    try {
      const stats = await this.apiCall('/api/teacher/dashboard');
      
      document.getElementById('dashboard-total-students').innerText = stats.total_students;
      document.getElementById('dashboard-avg-score').innerText = Math.round(stats.average_score);
      document.getElementById('dashboard-pass-rate').innerText = `${Math.round(stats.pass_rate)}%`;

      const tbody = document.getElementById('dashboard-hardest-subchapters');
      tbody.innerHTML = '';

      if (stats.failed_sub_chapters.length === 0) {
        tbody.innerHTML = '<tr><td colspan="3" style="text-align: center; color: var(--text-muted); padding: 2rem;">Tidak ada sub-bab materi yang terkendala. Semua siswa berkinerja baik!</td></tr>';
      } else {
        stats.failed_sub_chapters.forEach(sc => {
          const tr = document.createElement('tr');
          tr.innerHTML = `
            <td><strong>${sc.title}</strong></td>
            <td>${sc.material_title}</td>
            <td><span class="tag-fail-count">${sc.fail_count} Siswa</span></td>
          `;
          tbody.appendChild(tr);
        });
      }

    } catch (e) {
      this.showToast(e.message, "danger");
    } finally {
      this.showLoader(false);
    }
  }

  // --- NOTIFICATION TOAST & LOADING ANIMATION ---

  showToast(message, type = 'info') {
    const toast = document.getElementById('alert-toast');
    toast.className = `alert-toast ${type}`;
    document.getElementById('alert-toast-text').innerText = message;
    
    toast.classList.add('active');
    setTimeout(() => {
      toast.classList.remove('active');
    }, 4000);
  }

  showLoader(show) {
    const loader = document.getElementById('global-loader');
    if (show) {
      loader.classList.add('active');
    } else {
      loader.classList.remove('active');
    }
  }

  // --- LOCAL BROWSER SIMULATION ENGINE ---
  // In case the FastAPI backend is not running, we keep all database and core algorithms
  // locally persisted in localStorage.

  get localDb() {
    const appRef = this;
    
    return {
      init() {
        if (!localStorage.getItem('smartpath_sim_seeded')) {
          this.seed();
        }
      },
      
      seed() {
        console.log("Seeding simulated LocalStorage Database...");
        
        // 1. Initial Mock Users
        const users = [
          { id: 1, username: 'siswa', password_hash: 'siswa123', role: 'student' },
          { id: 2, username: 'guru', password_hash: 'guru123', role: 'teacher' }
        ];

        // 2. Initial Mock Course materials & Sub-chapters
        const m1_id = 101;
        const m2_id = 102;
        const m3_id = 103;
        const m4_id = 104;
        const m5_id = 105;
        const m6_id = 106;
        const m7_id = 107;

        const materials = [
          { id: m1_id, title: "Dasar HTML & Struktur Web", description: "Pelajari fondasi utama struktur halaman web menggunakan elemen semantik HTML5, form input, dan multimedia.", order: 1 },
          { id: m2_id, title: "Styling & Layout CSS Modern", description: "Mendesain halaman web responsif dengan Flexbox, CSS Grid, dan aturan Media Queries.", order: 2 },
          { id: m3_id, title: "Pemrograman JavaScript Dasar", description: "Memahami logika dasar pemrograman dengan variabel, tipe data, kondisional, fungsi, dan array.", order: 3 },
          { id: m4_id, title: "Manipulasi DOM & Event Handling", description: "Menghubungkan JavaScript dengan dokumen HTML untuk mengubah konten dan menangkap event interaksi pengguna.", order: 4 },
          { id: m5_id, title: "JavaScript Modern & Asinkron", description: "Menguasai sintaksis ES6+ terbaru, teknik asinkron dengan Promise, Fetch API, dan Async/Await.", order: 5 },
          { id: m6_id, title: "Version Control dengan Git", description: "Mengatur riwayat perubahan kode sumber secara kolaboratif menggunakan Git repository.", order: 6 },
          { id: m7_id, title: "Dasar Node.js & Server HTTP", description: "Menjalankan JavaScript di sisi server menggunakan runtime Node.js, mengelola package dengan NPM, dan membuat API server sederhana.", order: 7 }
        ];

        const subChapters = [
          // 1. HTML
          { id: 201, material_id: m1_id, title: "Tag & Semantik HTML5", order: 1, content: "<h3>Tag & Semantik HTML5</h3><p>HTML5 memperkenalkan tag semantik untuk menjelaskan struktur halaman secara logis. Elemen semantik seperti <code>&lt;header&gt;</code>, <code>&lt;nav&gt;</code>, <code>&lt;main&gt;</code>, <code>&lt;article&gt;</code>, <code>&lt;section&gt;</code>, dan <code>&lt;footer&gt;</code> menggantikan tag <code>&lt;div&gt;</code> yang tidak deskriptif.</p>" },
          { id: 202, material_id: m1_id, title: "Form & Input Kontrol", order: 2, content: "<h3>Form & Input Kontrol</h3><p>Elemen form digunakan untuk mengumpulkan data dari pengguna menggunakan tag <code>&lt;form&gt;</code> beserta input seperti <code>&lt;input&gt;</code>, <code>&lt;select&gt;</code>, dan <code>&lt;textarea&gt;</code>.</p>" },
          { id: 203, material_id: m1_id, title: "Multimedia & Link Navigasi", order: 3, content: "<h3>Multimedia & Link Navigasi</h3><p>Tautan web menggunakan tag anchor <code>&lt;a href='url'&gt;</code>. Tambahkan multimedia menggunakan tag <code>&lt;img&gt;</code>, <code>&lt;video&gt;</code>, atau <code>&lt;audio&gt;</code>.</p>" },
          
          // 2. CSS
          { id: 204, material_id: m2_id, title: "Flexbox Layout", order: 1, content: "<h3>Flexbox Layout</h3><p>Flexbox mempermudah penyusunan elemen di sepanjang sumbu baris atau kolom secara dinamis dengan properti <code>display: flex;</code> dan perataan <code>justify-content</code>.</p>" },
          { id: 205, material_id: m2_id, title: "CSS Grid Layout", order: 2, content: "<h3>CSS Grid Layout</h3><p>CSS Grid Layout adalah sistem tata letak dua dimensi (baris dan kolom). Aktifkan dengan <code>display: grid;</code> dan gunakan <code>grid-template-columns</code>.</p>" },
          { id: 206, material_id: m2_id, title: "Desain Responsif & Media Queries", order: 3, content: "<h3>Desain Responsif & Media Queries</h3><p>Gunakan aturan media query <code>@media (max-width: 768px)</code> untuk menerapkan CSS responsif pada ukuran perangkat yang bervariasi.</p>" },

          // 3. JS Dasar
          { id: 207, material_id: m3_id, title: "Variabel & Tipe Data", order: 1, content: "<h3>Variabel & Tipe Data</h3><p>JavaScript dideklarasikan dengan <code>const</code> (tidak dapat diubah) atau <code>let</code> (bisa diubah). Operasi pengecekan menggunakan <code>typeof</code>.</p>" },
          { id: 208, material_id: m3_id, title: "Struktur Kontrol Kondisional", order: 2, content: "<h3>Struktur Kontrol Kondisional</h3><p>Logika percabangan menggunakan sintaks <code>if-else</code>. Pembandingan nilai dan tipe data menggunakan <code>===</code>.</p>" },
          { id: 209, material_id: m3_id, title: "Fungsi & Array", order: 3, content: "<h3>Fungsi & Array</h3><p>Bungkus logika kode ke dalam fungsi <code>function()</code> atau <code>() => {}</code>. Manipulasi data array menggunakan <code>push()</code> atau <code>filter()</code>.</p>" },

          // 4. DOM
          { id: 210, material_id: m4_id, title: "Seleksi Elemen DOM", order: 1, content: "<h3>Seleksi Elemen DOM</h3><p>DOM merepresentasikan HTML sebagai objek terstruktur. Seleksi elemen dengan <code>document.getElementById()</code> atau <code>document.querySelector()</code>.</p>" },
          { id: 211, material_id: m4_id, title: "Modifikasi Elemen & Class", order: 2, content: "<h3>Modifikasi Elemen & Class</h3><p>Ubah konten elemen menggunakan properti <code>textContent</code> atau manipulasi daftar class CSS menggunakan <code>el.classList.add()</code>.</p>" },
          { id: 212, material_id: m4_id, title: "Menangani Event & Event Bubbling", order: 3, content: "<h3>Menangani Event & Event Bubbling</h3><p>Dengarkan interaksi pengguna menggunakan <code>addEventListener()</code> dan batasi bubbling menggunakan <code>event.stopPropagation()</code>.</p>" },

          // 5. JS Async
          { id: 213, material_id: m5_id, title: "Sintaksis ES6+", order: 1, content: "<h3>Sintaksis ES6+</h3><p>Gunakan template literal backtick <code>`Hello ${name}`</code> dan teknik destructuring assignment untuk penulisan kode modern.</p>" },
          { id: 214, material_id: m5_id, title: "Promise & Fetch API", order: 2, content: "<h3>Promise & Fetch API</h3><p>Kirim AJAX request via <code>fetch()</code> yang mengembalikan Promise dengan callback <code>then()</code> untuk sukses dan <code>catch()</code> untuk gagal.</p>" },
          { id: 215, material_id: m5_id, title: "Async/Await & Penanganan Error", order: 3, content: "<h3>Async/Await & Penanganan Error</h3><p>Sintaks <code>async</code> dan <code>await</code> mempermudah pembacaan kode asinkron. Bungkus kode ke dalam blok <code>try-catch</code> untuk penanganan error.</p>" },

          // 6. Git
          { id: 216, material_id: m6_id, title: "Konsep Git & Repository", order: 1, content: "<h3>Konsep Git & Repository</h3><p>Git melacak versi kode lokal. Mulai dengan <code>git init</code> atau salin proyek terpusat dari server remote menggunakan <code>git clone</code>.</p>" },
          { id: 217, material_id: m6_id, title: "Commit & History Git", order: 2, content: "<h3>Commit & History Git</h3><p>Gunakan <code>git add .</code> untuk merekam perubahan ke staging area dan lakukan <code>git commit -m 'pesan'</code> untuk menyimpannya permanen.</p>" },
          { id: 218, material_id: m6_id, title: "Percabangan & Merge", order: 3, content: "<h3>Percabangan & Merge</h3><p>Buat branch baru dengan <code>git checkout -b branch_name</code> dan gabungkan kembali menggunakan <code>git merge</code>.</p>" },

          // 7. Node.js
          { id: 219, material_id: m7_id, title: "Pengenalan Node.js & NPM", order: 1, content: "<h3>Pengenalan Node.js & NPM</h3><p>Node.js mengeksekusi JavaScript di sisi backend server. NPM mengelola daftar paket library eksternal dalam berkas <code>package.json</code>.</p>" },
          { id: 220, material_id: m7_id, title: "HTTP Module & Web Server Sederhana", order: 2, content: "<h3>HTTP Module & Web Server Sederhana</h3><p>Gunakan modul <code>http</code> bawaan Node.js dan daftarkan port pendengar dengan <code>server.listen(port)</code> untuk melayani request HTTP.</p>" },
          { id: 221, material_id: m7_id, title: "Routing Dasar & Express.js", order: 3, content: "<h3>Routing Dasar & Express.js</h3><p>Express.js adalah framework minimalis untuk mempermudah routing HTTP GET/POST dan penanganan REST API middleware.</p>" }
        ];

        const questions = [
          // 201: HTML Semantik
          { id: 301, sub_chapter_id: 201, question_text: "Tag manakah yang digunakan untuk membuat judul utama pada halaman HTML?", option_a: "<p>", option_b: "<h1>", option_c: "<a>", option_d: "<div>", correct_option: "B", difficulty: 1, weight: 1.0 },
          { id: 302, sub_chapter_id: 201, question_text: "Elemen HTML manakah yang digunakan untuk menandai bagian kaki halaman (footer) secara semantik?", option_a: "<bottom>", option_b: "<end>", option_c: "<footer>", option_d: "<section>", correct_option: "C", difficulty: 2, weight: 2.0 },
          { id: 303, sub_chapter_id: 201, question_text: "Manakah dari elemen berikut yang merupakan elemen semantik murni dalam HTML5?", option_a: "<div>", option_b: "<span>", option_c: "<article>", option_d: "<b>", correct_option: "C", difficulty: 3, weight: 3.0 },

          // 202: Form
          { id: 304, sub_chapter_id: 202, question_text: "Tag mana yang digunakan untuk membuat form input teks dasar di HTML?", option_a: "<input>", option_b: "<text>", option_c: "<form>", option_d: "<button>", correct_option: "A", difficulty: 1, weight: 1.0 },
          { id: 305, sub_chapter_id: 202, question_text: "Properti/atribut mana yang digunakan untuk mengelompokkan beberapa radio button agar hanya satu yang bisa dipilih?", option_a: "id", option_b: "name", option_c: "class", option_d: "group", correct_option: "B", difficulty: 2, weight: 2.0 },
          { id: 306, sub_chapter_id: 202, question_text: "Bagaimana cara membuat input field yang hanya menerima angka dan harus diisi sebelum form dikirim?", option_a: "<input type='text' required>", option_b: "<input type='number'>", option_c: "<input type='number' required>", option_d: "<input type='integer'>", correct_option: "C", difficulty: 3, weight: 3.0 },

          // 203: Multimedia
          { id: 307, sub_chapter_id: 203, question_text: "Atribut mana yang digunakan untuk menentukan alamat URL tujuan pada tag anchor <a>?", option_a: "href", option_b: "src", option_c: "link", option_d: "target", correct_option: "A", difficulty: 1, weight: 1.0 },
          { id: 308, sub_chapter_id: 203, question_text: "Atribut apa yang harus ditambahkan pada tag <img> untuk menampilkan teks alternatif jika gambar gagal dimuat?", option_a: "title", option_b: "alt", option_c: "src", option_d: "description", correct_option: "B", difficulty: 2, weight: 2.0 },
          { id: 309, sub_chapter_id: 203, question_text: "Manakah atribut & nilai yang benar untuk membuka tautan di tab browser baru secara otomatis?", option_a: "target='_new'", option_b: "target='tab'", option_c: "target='_self'", option_d: "target='_blank'", correct_option: "D", difficulty: 3, weight: 3.0 },

          // 204: Flexbox
          { id: 310, sub_chapter_id: 204, question_text: "Properti CSS mana yang digunakan untuk mengaktifkan kontainer Flexbox?", option_a: "display: flex", option_b: "layout: flex", option_c: "position: flex", option_d: "display: block-flex", correct_option: "A", difficulty: 1, weight: 1.0 },
          { id: 311, sub_chapter_id: 204, question_text: "Properti mana yang digunakan untuk mengatur perataan elemen di sepanjang sumbu utama (main axis) pada Flexbox?", option_a: "align-items", option_b: "justify-content", option_c: "align-content", option_d: "flex-direction", correct_option: "B", difficulty: 2, weight: 2.0 },
          { id: 312, sub_chapter_id: 204, question_text: "Properti flex-grow bernilai 2 pada suatu elemen berarti...", option_a: "Elemen tersebut berukuran 2 kali lipat dari aslinya", option_b: "Lebar elemen diatur menjadi 200px", option_c: "Elemen tumbuh mengisi sisa ruang 2 kali lebih banyak dibanding elemen ber-flex-grow 1", option_d: "Tinggi elemen bertambah 2%", correct_option: "C", difficulty: 3, weight: 3.0 },

          // 205: CSS Grid
          { id: 313, sub_chapter_id: 205, question_text: "Properti CSS mana yang digunakan untuk mengaktifkan Grid Layout?", option_a: "display: grid", option_b: "layout: grid", option_c: "grid: active", option_d: "display: table-grid", correct_option: "A", difficulty: 1, weight: 1.0 },
          { id: 314, sub_chapter_id: 205, question_text: "Bagaimana cara membuat grid dengan 3 kolom dengan lebar yang sama menggunakan unit fraction?", option_a: "grid-template-columns: 33% 33% 33%", option_b: "grid-template-columns: repeat(3, 1fr)", option_c: "grid-columns: 3fr", option_d: "grid-template-columns: 3fr", correct_option: "B", difficulty: 2, weight: 2.0 },
          { id: 315, sub_chapter_id: 205, question_text: "Properti mana yang menggabungkan jarak antar baris (row-gap) dan antar kolom (column-gap)?", option_a: "margin", option_b: "padding", option_c: "gap", option_d: "spacing", correct_option: "C", difficulty: 3, weight: 3.0 },

          // 206: Responsive
          { id: 316, sub_chapter_id: 206, question_text: "Simbol CSS mana yang menandai dimulainya aturan Media Query?", option_a: "@media", option_b: "#media", option_c: ".media", option_d: "$media", correct_option: "A", difficulty: 1, weight: 1.0 },
          { id: 317, sub_chapter_id: 206, question_text: "Manakah media query yang menargetkan layar dengan lebar maksimal 768 piksel?", option_a: "@media (min-width: 768px)", option_b: "@media (max-width: 768px)", option_c: "@media (width == 768px)", option_d: "@media (device-width: 768px)", correct_option: "B", difficulty: 2, weight: 2.0 },
          { id: 318, sub_chapter_id: 206, question_text: "Konsep Mobile-First Design berarti...", option_a: "Menulis style dasar untuk layar kecil terlebih dahulu, lalu min-width media query untuk layar besar", option_b: "Aplikasi dibuat hanya untuk smartphone", option_c: "Menyembunyikan menu di desktop dan menampilkannya di mobile", option_d: "Menerapkan style desktop dan mengecilkannya menggunakan max-width", correct_option: "A", difficulty: 3, weight: 3.0 },

          // 207: JS Variables
          { id: 319, sub_chapter_id: 207, question_text: "Kata kunci deklarasi variabel mana yang nilainya tidak dapat ditugaskan kembali (konstan)?", option_a: "var", option_b: "let", option_c: "const", option_d: "def", correct_option: "C", difficulty: 1, weight: 1.0 },
          { id: 320, sub_chapter_id: 207, question_text: "Apa hasil dari operasi typeof null di JavaScript?", option_a: "'null'", option_b: "'undefined'", option_c: "'object'", option_d: "'number'", correct_option: "C", difficulty: 2, weight: 2.0 },
          { id: 321, sub_chapter_id: 207, question_text: "Apa hasil dari typeof NaN (Not a Number) di JavaScript?", option_a: "'number'", option_b: "'NaN'", option_c: "'undefined'", option_d: "'object'", correct_option: "A", difficulty: 3, weight: 3.0 },

          // 208: JS Conditional
          { id: 322, sub_chapter_id: 208, question_text: "Struktur kondisional dasar di JavaScript menggunakan kata kunci...", option_a: "select", option_b: "switch-case", option_c: "if-else", option_d: "loop-if", correct_option: "C", difficulty: 1, weight: 1.0 },
          { id: 323, sub_chapter_id: 208, question_text: "Operator logika mana yang merepresentasikan logika DAN (AND) di JavaScript?", option_a: "||", option_b: "&&", option_c: "!", option_d: "and", correct_option: "B", difficulty: 2, weight: 2.0 },
          { id: 324, sub_chapter_id: 208, question_text: "Apa perbedaan antara operator == dan === di JavaScript?", option_a: "=== mengecek nilai dan tipe data, sedangkan == hanya mengecek nilai", option_b: "=== hanya mengecek tipe data saja", option_c: "== mengecek nilai dan tipe data, sedangkan === hanya mengecek nilai", option_d: "Tidak ada perbedaan antara keduanya", correct_option: "A", difficulty: 3, weight: 3.0 },

          // 209: JS Function/Array
          { id: 325, sub_chapter_id: 209, question_text: "Metode array mana yang digunakan untuk menambahkan elemen baru di akhir array?", option_a: "push()", option_b: "pop()", option_c: "shift()", option_d: "unshift()", correct_option: "A", difficulty: 1, weight: 1.0 },
          { id: 326, sub_chapter_id: 209, question_text: "Bagaimana cara mendeklarasikan arrow function sederhana di ES6?", option_a: "function myFunc() {}", option_b: "const myFunc = () => {}", option_c: "const myFunc = function() {}", option_d: "myFunc() => {}", correct_option: "B", difficulty: 2, weight: 2.0 },
          { id: 327, sub_chapter_id: 209, question_text: "Metode array manakah yang digunakan untuk menyaring elemen array berdasarkan kondisi tertentu dan menghasilkan array baru?", option_a: "map()", option_b: "reduce()", option_c: "filter()", option_d: "forEach()", correct_option: "C", difficulty: 3, weight: 3.0 },

          // 210: DOM Selection
          { id: 328, sub_chapter_id: 210, question_text: "Metode mana yang digunakan untuk memilih elemen berdasarkan ID uniknya?", option_a: "document.getElementsByTagName()", option_b: "document.getElementById()", option_c: "document.querySelector()", option_d: "document.getElementsByClassName()", correct_option: "B", difficulty: 1, weight: 1.0 },
          { id: 329, sub_chapter_id: 210, question_text: "Metode mana yang paling fleksibel untuk memilih satu elemen pertama menggunakan CSS selector di JS?", option_a: "document.getElementById()", option_b: "document.querySelectorAll()", option_c: "document.querySelector()", option_d: "document.getElementBySelector()", correct_option: "C", difficulty: 2, weight: 2.0 },
          { id: 330, sub_chapter_id: 210, question_text: "Apa tipe data/koleksi objek yang dikembalikan oleh metode document.getElementsByClassName()?", option_a: "HTMLCollection", option_b: "Array murni", option_c: "NodeList", option_d: "String JSON", correct_option: "A", difficulty: 3, weight: 3.0 },

          // 211: DOM Mod
          { id: 331, sub_chapter_id: 211, question_text: "Properti mana yang digunakan untuk mengubah konten teks saja di dalam elemen DOM secara aman?", option_a: "value", option_b: "innerHTML", option_c: "textContent", option_d: "text", correct_option: "C", difficulty: 1, weight: 1.0 },
          { id: 332, sub_chapter_id: 211, question_text: "Bagaimana cara menambahkan class baru 'active' pada suatu elemen DOM yang disimpan dalam variabel 'el'?", option_a: "el.class = 'active'", option_b: "el.classList.add('active')", option_c: "el.classList.set('active')", option_d: "el.className.insert('active')", correct_option: "B", difficulty: 2, weight: 2.0 },
          { id: 333, sub_chapter_id: 211, question_text: "Bagaimana cara membuat elemen <div> baru di memori sebelum ditambahkan ke dalam dokumen DOM?", option_a: "document.createElement('div')", option_b: "document.newElement('div')", option_c: "new HTMLDivElement()", option_d: "document.create('div')", correct_option: "A", difficulty: 3, weight: 3.0 },

          // 212: DOM Events
          { id: 334, sub_chapter_id: 212, question_text: "Metode mana yang digunakan untuk mendengarkan event klik atau input pada elemen?", option_a: "listenEvent()", option_b: "addEventListener()", option_c: "attachOnClick()", option_d: "onEvent()", correct_option: "B", difficulty: 1, weight: 1.0 },
          { id: 335, sub_chapter_id: 212, question_text: "Bagaimana cara menghentikan aksi bawaan (seperti reload) dari sebuah form submit di event handler?", option_a: "event.stop()", option_b: "event.stopPropagation()", option_c: "event.preventDefault()", option_d: "return false", correct_option: "C", difficulty: 2, weight: 2.0 },
          { id: 336, sub_chapter_id: 212, question_text: "Metode mana yang digunakan untuk menghentikan penyebaran event (event bubbling) ke elemen induk?", option_a: "event.stopPropagation()", option_b: "event.preventDefault()", option_c: "event.stopPropagationOnly()", option_d: "event.cancelBubbleOnly()", correct_option: "A", difficulty: 3, weight: 3.0 },

          // 213: ES6
          { id: 337, sub_chapter_id: 213, question_text: "Bagaimana cara menulis template literal yang mendukung interpolasi variabel di JavaScript?", option_a: "'Hello \${name}'", option_b: "`Hello \${name}`", option_c: '\"Hello \${name}\"', option_d: "Hello + name", correct_option: "B", difficulty: 1, weight: 1.0 },
          { id: 338, sub_chapter_id: 213, question_text: "Teknik/operator mana yang digunakan untuk menyalin semua properti objek A ke objek B secara singkat di ES6?", option_a: "Assignment (=)", "b": "Metode Object.copy()", "c": "Spread operator (...)", "d": "Rest parameter (...)", correct_option: "C", difficulty: 2, weight: 2.0 },
          { id: 339, sub_chapter_id: 213, question_text: "Apa output dari baris kode berikut: const { name, age } = { name: 'Budi', age: 20 }; console.log(name, age);?", option_a: "Budi 20", option_b: "name age", option_c: "undefined undefined", option_d: "{ name: 'Budi', age: 20 }", correct_option: "A", difficulty: 3, weight: 3.0 },

          // 214: Promise
          { id: 340, sub_chapter_id: 214, question_text: "Fungsi bawaan browser modern manakah yang digunakan untuk mengirim permintaan HTTP (AJAX) berbasis Promise?", option_a: "xmlHttpRequest()", option_b: "ajax()", option_c: "fetch()", option_d: "http.get()", correct_option: "C", difficulty: 1, weight: 1.0 },
          { id: 341, sub_chapter_id: 214, question_text: "Metode Promise manakah yang dijalankan saat operasi asinkron berhasil diselesaikan (resolved)?", option_a: "catch()", option_b: "then()", option_c: "finally()", option_d: "resolve()", correct_option: "B", difficulty: 2, weight: 2.0 },
          { id: 342, sub_chapter_id: 214, question_text: "Apa fungsi utama dari Promise.all()?", option_a: "Menjalankan beberapa Promise secara paralel dan menunggu semuanya selesai", option_b: "Membuat satu Promise berjalan berkali-kali", option_c: "Mengubah kode asinkron menjadi sinkron", option_d: "Menghapus semua Promise yang sedang berjalan", correct_option: "A", difficulty: 3, weight: 3.0 },

          // 215: Async/Await
          { id: 343, sub_chapter_id: 215, question_text: "Kata kunci mana yang diletakkan sebelum definisi fungsi untuk menandakan fungsi asinkron?", option_a: "await", option_b: "async", option_c: "promise", option_d: "asynchronus", correct_option: "B", difficulty: 1, weight: 1.0 },
          { id: 344, sub_chapter_id: 215, question_text: "Blok kontrol mana yang digunakan untuk menangkap error dalam operasi async/await?", option_a: "if-else", option_b: "switch-case", option_c: "try-catch", option_d: "throw-error", correct_option: "C", difficulty: 2, weight: 2.0 },
          { id: 345, sub_chapter_id: 215, question_text: "Mengapa kita menggunakan kata kunci 'await' di dalam fungsi asinkron?", option_a: "Untuk menunda eksekusi baris berikutnya hingga Promise tersebut selesai (resolved/rejected)", option_b: "Untuk mempercepat jalannya Promise", option_c: "Untuk membuat variabel baru secara otomatis", option_d: "Untuk menangkap error dari server", correct_option: "A", difficulty: 3, weight: 3.0 },

          // 216: Git Concept
          { id: 346, sub_chapter_id: 216, question_text: "Perintah Git mana yang digunakan untuk menginisialisasi repositori Git baru di direktori saat ini?", option_a: "git init", option_b: "git create", option_c: "git clone", option_d: "git setup", correct_option: "A", difficulty: 1, weight: 1.0 },
          { id: 347, sub_chapter_id: 216, question_text: "Bagaimana cara menyalin repositori Git jarak jauh (remote repository) ke komputer lokal?", option_a: "git download <url>", option_b: "git clone <url>", option_c: "git copy <url>", option_d: "git import <url>", correct_option: "B", difficulty: 2, weight: 2.0 },
          { id: 348, sub_chapter_id: 216, question_text: "File khusus manakah yang digunakan untuk mengabaikan file tertentu agar tidak dilacak oleh Git?", option_a: ".gitignore", option_b: ".gitconfig", option_c: ".gitkeep", option_d: "exclude.txt", correct_option: "A", difficulty: 3, weight: 3.0 },

          // 217: Git Commit
          { id: 349, sub_chapter_id: 217, question_text: "Perintah Git mana yang digunakan untuk merekam perubahan yang telah disimpan di staging area ke dalam history?", option_a: "git save", option_b: "git commit -m 'pesan'", option_c: "git add", option_d: "git push", correct_option: "B", difficulty: 1, weight: 1.0 },
          { id: 350, sub_chapter_id: 217, question_text: "Perintah mana yang memindahkan perubahan dari direktori kerja (working directory) ke staging area?", option_a: "git commit", option_b: "git push", option_c: "git add .", option_d: "git status", correct_option: "C", difficulty: 2, weight: 2.0 },
          { id: 351, sub_chapter_id: 217, question_text: "Bagaimana cara melihat riwayat commit Git secara ringkas satu baris?", option_a: "git history", option_b: "git log --oneline", option_c: "git show", option_d: "git list --short", correct_option: "B", difficulty: 3, weight: 3.0 },

          // 218: Git Branch
          { id: 352, sub_chapter_id: 218, question_text: "Perintah Git mana yang digunakan untuk berpindah ke branch lain?", option_a: "git move <branch>", option_b: "git checkout <branch>", option_c: "git branch <branch>", option_d: "git switch-to <branch>", correct_option: "B", difficulty: 1, weight: 1.0 },
          { id: 353, sub_chapter_id: 218, question_text: "Bagaimana cara membuat branch baru bernama 'feature-login' dan langsung berpindah ke branch tersebut?", option_a: "git branch feature-login", option_b: "git checkout feature-login", option_c: "git checkout -b feature-login", option_d: "git create-branch feature-login", correct_option: "C", difficulty: 2, weight: 2.0 },
          { id: 354, sub_chapter_id: 218, question_text: "Apa yang terjadi jika terjadi konflik saat menggabungkan (merge) dua branch?", option_a: "Git menunda proses merge dan meminta developer menyelesaikan konflik baris kode secara manual", option_b: "Git otomatis menghapus salah satu branch", option_c: "Git mematikan sistem operasi", option_d: "Program otomatis tidak bisa dijalankan selamanya", correct_option: "A", difficulty: 3, weight: 3.0 },

          // 219: Node.js Intro
          { id: 355, sub_chapter_id: 219, question_text: "Apa fungsi utama dari NPM (Node Package Manager)?", option_a: "Mengompilasi file HTML", option_b: "Mengelola package dan dependensi eksternal proyek Node.js", option_c: "Menjalankan database MySQL", option_d: "Membuat desain visual website", correct_option: "B", difficulty: 1, weight: 1.0 },
          { id: 356, sub_chapter_id: 219, question_text: "File manakah yang berisi metadata proyek Node.js beserta daftar dependensi kodenya?", option_a: "index.js", option_b: "node_modules", option_c: "package.json", option_d: "npm.config", correct_option: "C", difficulty: 2, weight: 2.0 },
          { id: 357, sub_chapter_id: 219, question_text: "Bagaimana cara menjalankan file JavaScript bernama 'app.js' menggunakan runtime Node.js dari terminal?", option_a: "node app.js", option_b: "npm run app.js", option_c: "run app.js", option_d: "start node app.js", correct_option: "A", difficulty: 3, weight: 3.0 },

          // 220: Node HTTP
          { id: 358, sub_chapter_id: 220, question_text: "Module bawaan Node.js mana yang digunakan untuk membuat server web?", option_a: "fs", option_b: "path", option_c: "http", option_d: "url", correct_option: "C", difficulty: 1, weight: 1.0 },
          { id: 359, sub_chapter_id: 220, question_text: "Metode HTTP Server mana yang digunakan untuk mendengarkan koneksi pada port tertentu?", option_a: "server.start()", option_b: "server.listen(port)", option_c: "server.connect()", option_d: "server.run()", correct_option: "B", difficulty: 2, weight: 2.0 },
          { id: 360, sub_chapter_id: 220, question_text: "Bagaimana cara mengirim status code 404 dan tipe konten JSON ke client pada objek respon (res) HTTP bawaan Node.js?", option_a: "res.writeHead(404, {'Content-Type': 'application/json'})", option_b: "res.status(404).send()", option_c: "res.setJsonHeaders()", option_d: "res.write(404)", correct_option: "A", difficulty: 3, weight: 3.0 },

          // 221: Express.js
          { id: 361, sub_chapter_id: 221, question_text: "Express.js adalah...", option_a: "Database NoSQL untuk Node.js", option_b: "Framework web minimalis untuk Node.js", option_c: "Nama alternatif dari Node Package Manager", option_d: "Browser web bawaan Node.js", correct_option: "B", difficulty: 1, weight: 1.0 },
          { id: 362, sub_chapter_id: 221, question_text: "Bagaimana cara membuat rute HTTP GET untuk path '/users' di Express.js?", option_a: "app.get('/users', (req, res) => {})", option_b: "app.route('/users', 'GET')", option_c: "app.post('/users', (req, res) => {})", option_d: "app.get('/users')", correct_option: "A", difficulty: 2, weight: 2.0 },
          { id: 363, sub_chapter_id: 221, question_text: "Apa kegunaan dari 'middleware' dalam Express.js?", option_a: "Untuk menghubungkan server ke kabel LAN", "b": "Untuk memformat tampilan CSS di browser", "c": "Fungsi perantara untuk mengakses & memproses objek request-response sebelum sampai ke rute utama", "d": "Untuk mengompilasi JavaScript menjadi kode mesin binary", correct_option: "C", difficulty: 3, weight: 3.0 }
        ];

        // Seeding database
        localStorage.setItem('sim_users', JSON.stringify(users));
        localStorage.setItem('sim_materials', JSON.stringify(materials));
        localStorage.setItem('sim_sub_chapters', JSON.stringify(subChapters));
        localStorage.setItem('sim_questions', JSON.stringify(questions));
        localStorage.setItem('sim_progress', JSON.stringify([]));
        localStorage.setItem('sim_understandings', JSON.stringify([]));
        localStorage.setItem('sim_attempts', JSON.stringify([]));
        localStorage.setItem('smartpath_sim_seeded', '1');
      },

      simulateCall(endpoint, method, body, token) {
        return new Promise((resolve, reject) => {
          setTimeout(() => {
            try {
              // Parse user context from Mock JWT Token (we just store username as the token string itself)
              let loggedInUser = null;
              if (token) {
                const users = JSON.parse(localStorage.getItem('sim_users') || '[]');
                loggedInUser = users.find(u => u.username === token);
              }

              // --- 1. POST /api/register ---
              if (endpoint === '/api/register' && method === 'POST') {
                const users = JSON.parse(localStorage.getItem('sim_users') || '[]');
                if (users.find(u => u.username === body.username)) {
                  return reject(new Error("Username sudah terdaftar."));
                }
                const newUserId = users.length + 1;
                const newUser = { id: newUserId, username: body.username, password_hash: body.password, role: body.role };
                users.push(newUser);
                localStorage.setItem('sim_users', JSON.stringify(users));

                // Seeding Initial student progress
                if (body.role === 'student') {
                  const progress = JSON.parse(localStorage.getItem('sim_progress') || '[]');
                  const materials = JSON.parse(localStorage.getItem('sim_materials') || '[]');
                  materials.forEach((m, idx) => {
                    progress.push({
                      user_id: newUserId,
                      material_id: m.id,
                      status: idx === 0 ? 'unlocked' : 'locked',
                      score: null
                    });
                  });
                  localStorage.setItem('sim_progress', JSON.stringify(progress));
                }
                return resolve(newUser);
              }

              // --- 2. POST /api/login ---
              if (endpoint === '/api/login' && method === 'POST') {
                const users = JSON.parse(localStorage.getItem('sim_users') || '[]');
                const found = users.find(u => u.username === body.username && u.password_hash === body.password);
                if (!found) {
                  return reject(new Error("Username atau password salah."));
                }
                // Generate a simple token which is just their username for simplicity
                return resolve({ access_token: found.username, token_type: 'bearer' });
              }

              // Check authorization for all endpoints below
              if (!loggedInUser) {
                return reject(new Error("Unauthorized. Silakan masuk kembali."));
              }

              // --- 3. GET /api/user/me ---
              if (endpoint === '/api/user/me' && method === 'GET') {
                return resolve(loggedInUser);
              }

              // --- 4. GET /api/materials ---
              if (endpoint === '/api/materials' && method === 'GET') {
                const materials = JSON.parse(localStorage.getItem('sim_materials') || '[]');
                if (loggedInUser.role === 'teacher') {
                  return resolve(materials.map(m => ({ ...m, status: 'unlocked', score: null })));
                }

                const progress = JSON.parse(localStorage.getItem('sim_progress') || '[]');
                const userProgress = progress.filter(p => p.user_id === loggedInUser.id);
                
                const result = materials.map(m => {
                  const prog = userProgress.find(p => p.material_id === m.id);
                  return {
                    id: m.id,
                    title: m.title,
                    description: m.description,
                    order: m.order,
                    status: prog ? prog.status : 'locked',
                    score: prog ? prog.score : null
                  };
                });
                return resolve(result);
              }

              // --- 5. GET /api/materials/{id} ---
              const matDetailRegex = /^\/api\/materials\/(\d+)$/;
              if (matDetailRegex.test(endpoint) && method === 'GET') {
                const matId = parseInt(endpoint.match(matDetailRegex)[1]);
                const materials = JSON.parse(localStorage.getItem('sim_materials') || '[]');
                const material = materials.find(m => m.id === matId);
                if (!material) return reject(new Error("Materi tidak ditemukan."));

                // Access check
                let statusVal = 'unlocked';
                if (loggedInUser.role === 'student') {
                  const progress = JSON.parse(localStorage.getItem('sim_progress') || '[]');
                  const prog = progress.find(p => p.user_id === loggedInUser.id && p.material_id === matId);
                  if (!prog || prog.status === 'locked') {
                    return reject(new Error("Materi ini masih terkunci."));
                  }
                  statusVal = prog.status;
                }

                const subChapters = JSON.parse(localStorage.getItem('sim_sub_chapters') || '[]');
                const matSubChapters = subChapters.filter(sc => sc.material_id === matId).sort((a,b)=>a.order - b.order);

                // Understandings map
                const understandings = JSON.parse(localStorage.getItem('sim_understandings') || '[]');
                const userUnderstandings = understandings.filter(u => u.user_id === loggedInUser.id);

                const subChapterResponses = matSubChapters.map(sc => {
                  const und = userUnderstandings.find(u => u.sub_chapter_id === sc.id);
                  return {
                    id: sc.id,
                    material_id: sc.material_id,
                    title: sc.title,
                    content: sc.content,
                    order: sc.order,
                    status: und ? und.status : 'understood'
                  };
                });

                return resolve({
                  id: material.id,
                  title: material.title,
                  description: material.description,
                  order: material.order,
                  status: statusVal,
                  sub_chapters: subChapterResponses
                });
              }

              // --- 6. POST /api/quiz/start ---
              if (endpoint === '/api/quiz/start' && method === 'POST') {
                const matId = body.material_id;
                const subChapters = JSON.parse(localStorage.getItem('sim_sub_chapters') || '[]');
                const matSubChapters = subChapters.filter(sc => sc.material_id === matId).sort((a,b)=>a.order - b.order);
                if (matSubChapters.length === 0) {
                  return reject(new Error("Materi tidak memiliki sub-bab kuis."));
                }

                const subChapterIds = matSubChapters.map(sc => sc.id);
                const firstScId = subChapterIds[0];
                const questions = JSON.parse(localStorage.getItem('sim_questions') || '[]');
                
                // Get Medium question
                const question = questions.find(q => q.sub_chapter_id === firstScId && q.difficulty === 2);
                if (!question) return reject(new Error("Soal kuis tidak ditemukan."));

                // Store session in localStorage (sim_quiz_sessions)
                const sessionId = 'session_' + Math.random().toString(36).substring(2, 15);
                const sessionData = {
                  user_id: loggedInUser.id,
                  material_id: matId,
                  sub_chapter_ids: subChapterIds,
                  current_index: 0,
                  difficulty: 2,
                  incorrect_sub_chapters: [],
                  history: []
                };

                localStorage.setItem(`sim_sess_${sessionId}`, JSON.stringify(sessionData));

                return resolve({
                  session_id: sessionId,
                  first_question: {
                    id: question.id,
                    sub_chapter_id: question.sub_chapter_id,
                    question_text: question.question_text,
                    option_a: question.option_a,
                    option_b: question.option_b,
                    option_c: question.option_c,
                    option_d: question.option_d,
                    difficulty: question.difficulty,
                    weight: question.weight,
                    question_index: 1
                  },
                  total_questions: subChapterIds.length
                });
              }

              // --- 7. POST /api/quiz/submit-answer ---
              if (endpoint === '/api/quiz/submit-answer' && method === 'POST') {
                const sessionKey = `sim_sess_${body.session_id}`;
                const sessionStr = localStorage.getItem(sessionKey);
                if (!sessionStr) return reject(new Error("Sesi kuis tidak aktif atau kadaluarsa."));
                const session = JSON.parse(sessionStr);

                const currentIdx = session.current_index;
                const subChapters = session.sub_chapter_ids;
                const currScId = subChapters[currentIdx];
                const currDifficulty = session.difficulty;

                const questions = JSON.parse(localStorage.getItem('sim_questions') || '[]');
                const question = questions.find(q => q.sub_chapter_id === currScId && q.difficulty === currDifficulty) || questions.find(q => q.sub_chapter_id === currScId);

                if (!question) return reject(new Error("Soal tidak ditemukan."));

                const isCorrect = body.selected_option.trim().toUpperCase() === question.correct_option.trim().toUpperCase();

                // Save to history
                session.history.push({
                  sub_chapter_id: currScId,
                  question_id: question.id,
                  difficulty: currDifficulty,
                  weight: question.weight,
                  selected_option: body.selected_option,
                  is_correct: isCorrect
                });

                // Adaptation algorithm
                let nextDifficulty = currDifficulty;
                if (isCorrect) {
                  nextDifficulty = Math.min(3, currDifficulty + 1);
                } else {
                  nextDifficulty = 1;
                  if (!session.incorrect_sub_chapters.includes(currScId)) {
                    session.incorrect_sub_chapters.push(currScId);
                  }
                }

                const nextIdx = currentIdx + 1;
                session.current_index = nextIdx;
                session.difficulty = nextDifficulty;

                localStorage.setItem(sessionKey, JSON.stringify(session));

                const isFinished = nextIdx >= subChapters.length;
                let nextQuestionResp = null;

                if (!isFinished) {
                  const nextScId = subChapters[nextIdx];
                  const nextQuestion = questions.find(q => q.sub_chapter_id === nextScId && q.difficulty === nextDifficulty) || questions.find(q => q.sub_chapter_id === nextScId);
                  
                  if (!nextQuestion) return reject(new Error("Soal selanjutnya tidak ditemukan."));
                  session.difficulty = nextQuestion.difficulty;
                  localStorage.setItem(sessionKey, JSON.stringify(session));

                  nextQuestionResp = {
                    id: nextQuestion.id,
                    sub_chapter_id: nextQuestion.sub_chapter_id,
                    question_text: nextQuestion.question_text,
                    option_a: nextQuestion.option_a,
                    option_b: nextQuestion.option_b,
                    option_c: nextQuestion.option_c,
                    option_d: nextQuestion.option_d,
                    difficulty: nextQuestion.difficulty,
                    weight: nextQuestion.weight,
                    question_index: nextIdx + 1
                  };
                }

                return resolve({
                  is_correct: isCorrect,
                  correct_option: question.correct_option,
                  next_question: nextQuestionResp,
                  is_finished: isFinished,
                  current_difficulty: nextDifficulty
                });
              }

              // --- 8. POST /api/quiz/finish ---
              if (endpoint === '/api/quiz/finish' && method === 'POST') {
                const sessionKey = `sim_sess_${body.session_id}`;
                const sessionStr = localStorage.getItem(sessionKey);
                if (!sessionStr) return reject(new Error("Sesi kuis tidak ditemukan."));
                const session = JSON.parse(sessionStr);

                const history = session.history;
                const totalWeight = history.reduce((acc, h) => acc + h.weight, 0);
                const correctWeight = history.reduce((acc, h) => acc + (h.is_correct ? h.weight : 0), 0);

                let score = 0.0;
                if (totalWeight > 0) {
                  score = Math.round((correctWeight / totalWeight) * 100 * 100) / 100;
                }
                const correctCount = history.filter(h => h.is_correct).length;
                const isPassed = score >= 70.0;

                // 1. Record Attempt
                const attempts = JSON.parse(localStorage.getItem('sim_attempts') || '[]');
                attempts.push({
                  user_id: loggedInUser.id,
                  material_id: session.material_id,
                  score: score,
                  is_passed: isPassed,
                  created_at: new Date().toISOString()
                });
                localStorage.setItem('sim_attempts', JSON.stringify(attempts));

                // 2. Record Understandings
                const understandings = JSON.parse(localStorage.getItem('sim_understandings') || '[]');
                session.sub_chapter_ids.forEach(subId => {
                  const statusVal = session.incorrect_sub_chapters.includes(subId) ? 'not_understood' : 'understood';
                  const existIdx = understandings.findIndex(u => u.user_id === loggedInUser.id && u.sub_chapter_id === subId);
                  
                  if (existIdx >= 0) {
                    understandings[existIdx].status = statusVal;
                  } else {
                    understandings.push({ user_id: loggedInUser.id, sub_chapter_id: subId, status: statusVal });
                  }
                });
                localStorage.setItem('sim_understandings', JSON.stringify(understandings));

                // 3. Unlock Next Material
                const progress = JSON.parse(localStorage.getItem('sim_progress') || '[]');
                const progIdx = progress.findIndex(p => p.user_id === loggedInUser.id && p.material_id === session.material_id);
                if (progIdx >= 0) {
                  progress[progIdx].score = score;
                  if (isPassed) {
                    progress[progIdx].status = 'completed';

                    // Find next material by order
                    const materials = JSON.parse(localStorage.getItem('sim_materials') || '[]');
                    const currMat = materials.find(m => m.id === session.material_id);
                    const nextMat = materials.find(m => m.order > currMat.order);
                    if (nextMat) {
                      const nextProgIdx = progress.findIndex(p => p.user_id === loggedInUser.id && p.material_id === nextMat.id);
                      if (nextProgIdx >= 0 && progress[nextProgIdx].status === 'locked') {
                        progress[nextProgIdx].status = 'unlocked';
                      }
                    }
                  }
                }
                localStorage.setItem('sim_progress', JSON.stringify(progress));

                // Find recommendations
                const subChapters = JSON.parse(localStorage.getItem('sim_sub_chapters') || '[]');
                const recommendations = session.incorrect_sub_chapters.map(id => {
                  const sc = subChapters.find(s => s.id === id);
                  return {
                    sub_chapter_id: id,
                    title: sc.title,
                    material_id: sc.material_id
                  };
                });

                // Clear session
                localStorage.removeItem(sessionKey);

                return resolve({
                  score,
                  is_passed: isPassed,
                  correct_count: correctCount,
                  total_questions: history.length,
                  recommendations
                });
              }

              // --- 9. GET /api/teacher/dashboard ---
              if (endpoint === '/api/teacher/dashboard' && method === 'GET') {
                if (loggedInUser.role !== 'teacher') {
                  return reject(new Error("Hanya pengajar yang dapat mengakses halaman ini."));
                }

                const users = JSON.parse(localStorage.getItem('sim_users') || '[]');
                const totalStudents = users.filter(u => u.role === 'student').length;

                const attempts = JSON.parse(localStorage.getItem('sim_attempts') || '[]');
                let averageScore = 0.0;
                let passRate = 0.0;

                if (attempts.length > 0) {
                  averageScore = attempts.reduce((acc, a) => acc + a.score, 0) / attempts.length;
                  const passes = attempts.filter(a => a.is_passed).length;
                  passRate = (passes / attempts.length) * 100;
                }

                const understandings = JSON.parse(localStorage.getItem('sim_understandings') || '[]');
                const subChapters = JSON.parse(localStorage.getItem('sim_sub_chapters') || '[]');
                const materials = JSON.parse(localStorage.getItem('sim_materials') || '[]');

                // Group by sub_chapter
                const failedSubChapters = [];
                subChapters.forEach(sc => {
                  const fails = understandings.filter(u => u.sub_chapter_id === sc.id && u.status === 'not_understood').length;
                  if (fails > 0) {
                    const mat = materials.find(m => m.id === sc.material_id);
                    failedSubChapters.push({
                      sub_chapter_id: sc.id,
                      title: sc.title,
                      material_title: mat.title,
                      fail_count: fails
                    });
                  }
                });

                failedSubChapters.sort((a,b)=>b.fail_count - a.fail_count);

                return resolve({
                  total_students: totalStudents,
                  average_score: averageScore,
                  pass_rate: passRate,
                  failed_sub_chapters: failedSubChapters
                });
              }

              // Endpoints not found
              return reject(new Error(`Endpoint mock [${method} ${endpoint}] tidak ditemukan.`));

            } catch (err) {
              return reject(err);
            }
          }, 400); // simulate network latency
        });
      }
    };
  }
}

// Instantiate and initialize on DOM load
const app = new SmartPathApp();
document.addEventListener('DOMContentLoaded', () => {
  app.init();
});
