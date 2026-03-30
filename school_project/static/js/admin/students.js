// ============================================================
// Admin Students — async/await/fetch + pagination (5/page)
// Fix: class_name now shown correctly using class_name from API
// ============================================================
document.addEventListener('DOMContentLoaded', () => {
    const studentModal    = new bootstrap.Modal(document.getElementById('studentModal'));
    const viewStudentModal= new bootstrap.Modal(document.getElementById('viewStudentModal'));
    const quickClassModal = new bootstrap.Modal(document.getElementById('quickAddClassModal'));
    const studentForm     = document.getElementById('studentForm');
    const tableBody       = document.getElementById('studentsTableBody');
    const classInput      = document.getElementById('studentClassId');

   
    let allStudents = [];
    let filteredStudents=[];
    let currentPage = 1;

    const resetForm = () => {
        studentForm.reset();
        document.getElementById('studentId').value = '';
        document.getElementById('studentModalTitle').textContent = 'Add Student';
    };

    // ---- Class dropdown ----
    const loadClassDropdown = async (selectId) => {
        try {
            const res = await fetch('/admin/classes/data');
            const result = await res.json();
            if (!result.success) return;
            classInput.innerHTML = `<option value="">Select Class</option>` +
                result.data.map(c => `<option value="${c.id}">${c.class_name}</option>`).join('');
            if (selectId) classInput.value = selectId;
        } catch (e) { console.error('class dropdown error'); }
    };

    // ---- Pagination ----
    const totalPages = () => Math.max(1, Math.ceil(filteredStudents.length / PAGE_SIZE));

    const renderPage = () => {
        const start = (currentPage - 1) * PAGE_SIZE;
        const slice = filteredStudents.slice(start, start + PAGE_SIZE);

        if (!slice.length) {
            tableBody.innerHTML = `<tr><td colspan="7" class="text-center py-4" style="color:var(--muted)">No students found</td></tr>`;
            renderPagination('studentsPagination');
            return;
        }

        tableBody.innerHTML = slice.map((s, idx) => `
            <tr>
                <td>${start + idx + 1}</td>
                <td><strong>${s.name}</strong></td>
                <td>${s.email}</td>
                <td>${s.age}</td>
                <td>${s.class_name || '—'}</td>
                <td>${s.gender}</td>
                <td>
                    <div class="d-flex gap-1 flex-wrap">
                        <button class="btn-action btn-view view-student-btn" data-id="${s.id}"><i class="fa-solid fa-eye"></i> View</button>
                        <button class="btn-action btn-edit edit-student-btn" data-id="${s.id}"><i class="fa-solid fa-pen"></i> Edit</button>
                        <button class="btn-action btn-delete delete-student-btn" data-id="${s.id}"><i class="fa-solid fa-trash"></i> Delete</button>
                    </div>
                </td>
            </tr>`).join('');

        renderPagination('studentsPagination');
    };

    const renderPagination = (containerId) => {
        const container = document.getElementById(containerId);
        if (!container) return;
        const tp = totalPages();
        // always show pagination even for 1 page

        let html = `<nav><ul class="pagination pagination-sm mb-0 flex-wrap">`;
        html += `<li class="page-item ${currentPage===1?'disabled':''}"><a class="page-link" href="#" data-page="${currentPage-1}">&laquo;</a></li>`;
        for (let p = 1; p <= tp; p++) {
            html += `<li class="page-item ${p===currentPage?'active':''}"><a class="page-link" href="#" data-page="${p}">${p}</a></li>`;
        }
        html += `<li class="page-item ${currentPage===tp?'disabled':''}"><a class="page-link" href="#" data-page="${currentPage+1}">&raquo;</a></li>`;
        html += `</ul></nav>`;
        container.innerHTML = html;

        container.querySelectorAll('[data-page]').forEach(a => {
            a.addEventListener('click', (e) => {
                e.preventDefault();
                const p = parseInt(a.dataset.page);
                if (p >= 1 && p <= tp) { currentPage = p; renderPage(); }
            });
        });
    };

    // ---- Load students ----
    const loadStudents = async () => {
        tableBody.innerHTML = `<tr><td colspan="7" class="text-center py-3" style="color:var(--muted)"><i class="fa-solid fa-spinner fa-spin me-2"></i>Loading...</td></tr>`;
        try {
            const res = await fetch('/admin/students/data');
            const result = await res.json();
            allStudents = result.success ? (result.data || []) : [];
            filteredStudents=  [...allStudents];
            currentPage = 1;
            renderPage();
        } catch (e) {
            tableBody.innerHTML = `<tr><td colspan="7" class="text-center py-4 text-danger">Error loading students</td></tr>`;
        }
    };

    const searchInput = document.getElementById('teacherSearch');

    if (searchInput) {
        searchInput.addEventListener('input', function () {

            const value = this.value.toLowerCase();

            filteredStudents = allStudents.filter(t =>
                t.name.toLowerCase().includes(value)
            );

            renderPage();
        });
    }


    // ---- View ----
    const viewStudent = async (id) => {
        try {
            const res = await fetch(`/admin/students/get/${id}`);
            const result = await res.json();
            if (!result.success) return alert(result.message);
            const s = result.data;
            const photo = s.photo
                ? `<img src="/static/uploads/${s.photo}" style="width:80px;height:80px;border-radius:50%;object-fit:cover;border:2px solid var(--border)">`
                : `<div style="width:80px;height:80px;border-radius:50%;background:var(--blue-soft);display:flex;align-items:center;justify-content:center;font-size:28px;color:var(--blue)"><i class="fa-solid fa-user-graduate"></i></div>`;
            const classOpt = classInput.querySelector(`option[value="${s.class_id}"]`);
            const className = classOpt ? classOpt.textContent : '—';
            document.getElementById('viewStudentBody').innerHTML = `
                <div class="text-center mb-3">${photo}</div>
                <div class="detail-row"><span class="detail-label">Full Name</span><span class="detail-value">${s.name}</span></div>
                <div class="detail-row"><span class="detail-label">Email</span><span class="detail-value">${s.email}</span></div>
                <div class="detail-row"><span class="detail-label">Age</span><span class="detail-value">${s.age}</span></div>
                <div class="detail-row"><span class="detail-label">Gender</span><span class="detail-value">${s.gender}</span></div>
                <div class="detail-row"><span class="detail-label">Class</span><span class="detail-value">${className}</span></div>
                <div class="detail-row"><span class="detail-label">Parent Name</span><span class="detail-value">${s.parent_name}</span></div>
                <div class="detail-row"><span class="detail-label">Parent Phone</span><span class="detail-value">${s.parent_phone}</span></div>
                <div class="detail-row"><span class="detail-label">Address</span><span class="detail-value">${s.address}</span></div>`;
            viewStudentModal.show();
        } catch (e) { alert('Unable to load student details'); }
    };

    // ---- Edit ----
    const editStudent = async (id) => {
        try {
            const res = await fetch(`/admin/students/get/${id}`);
            const result = await res.json();
            if (!result.success) return alert(result.message);
            const s = result.data;
            document.getElementById('studentId').value = s.id;
            document.getElementById('studentName').value = s.name;
            document.getElementById('studentEmail').value = s.email;
            document.getElementById('studentAge').value = s.age;
            document.getElementById('studentGender').value = s.gender;
            classInput.value = s.class_id;
            document.getElementById('parentName').value = s.parent_name;
            document.getElementById('parentPhone').value = s.parent_phone;
            document.getElementById('studentAddress').value = s.address;
            document.getElementById('studentModalTitle').textContent = 'Edit Student';
            studentModal.show();
        } catch (e) { alert('Unable to fetch student details'); }
    };

    // ---- Delete ----
    const deleteStudent = async (id) => {
        if (!confirm('Delete this student? This cannot be undone.')) return;
        try {
            const res = await fetch(`/admin/students/delete/${id}`, { method: 'DELETE' });
            const result = await res.json();
            alert(result.message);
            if (result.success) loadStudents();
        } catch (e) { alert('Unable to delete student'); }
    };

    document.getElementById('openAddStudentBtn').addEventListener('click', () => { resetForm(); studentModal.show(); });

    // Quick add class
    document.getElementById('openAddClassInlineBtn').addEventListener('click', () => {
        document.getElementById('quickClassName').value = '';
        quickClassModal.show();
    });

    document.getElementById('saveQuickClassBtn').addEventListener('click', async () => {
        const className = document.getElementById('quickClassName').value.trim();
        if (!className) { alert('Enter class name'); return; }
        try {
            const fd = new FormData();
            fd.append('class_name', className);
            const res = await fetch('/admin/classes/save', { method: 'POST', body: fd });
            const result = await res.json();
            if (!result.success) { alert(result.message); return; }
            await loadClassDropdown();
            for (let i = 0; i < classInput.options.length; i++) {
                if (classInput.options[i].text === className) { classInput.selectedIndex = i; break; }
            }
            quickClassModal.hide();
        } catch (e) { alert('Failed to save class'); }
    });

    studentForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        try {
            const res = await fetch('/admin/students/save', { method: 'POST', body: new FormData(studentForm) });
            const result = await res.json();
            alert(result.message);
            if (result.success) { studentModal.hide(); resetForm(); loadStudents(); }
        } catch (e) { alert('Unable to save student'); }
    });

    tableBody.addEventListener('click', (e) => {
        const view = e.target.closest('.view-student-btn');
        const edit = e.target.closest('.edit-student-btn');
        const del  = e.target.closest('.delete-student-btn');
        if (view) viewStudent(view.dataset.id);
        if (edit) editStudent(edit.dataset.id);
        if (del)  deleteStudent(del.dataset.id);
    });

    loadClassDropdown();
    loadStudents();
});
