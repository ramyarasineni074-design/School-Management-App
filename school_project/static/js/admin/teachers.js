// ============================================================
// Admin Teachers — async/await/fetch + client-side pagination
// ============================================================
document.addEventListener('DOMContentLoaded', () => {
    const teacherModal    = new bootstrap.Modal(document.getElementById('teacherModal'));
    const viewTeacherModal= new bootstrap.Modal(document.getElementById('viewTeacherModal'));
    const teacherForm     = document.getElementById('teacherForm');
    const tableBody       = document.getElementById('teachersTableBody');
    const openAddBtn      = document.getElementById('openAddTeacherBtn');

    
    let allTeachers = [];
    let filteredTeachers = [];
    let currentPage = 1;

    const resetForm = () => {
        teacherForm.reset();
        document.getElementById('teacherId').value = '';
        document.getElementById('teacherModalTitle').textContent = 'Add Teacher';
    };

    // ---- Pagination helpers ----
    const totalPages = () => Math.max(1, Math.ceil(filteredTeachers.length / PAGE_SIZE));

    const renderPage = () => {
        const start = (currentPage - 1) * PAGE_SIZE;
        const slice = filteredTeachers.slice(start, start + PAGE_SIZE);

        if (!slice.length) {
            tableBody.innerHTML = `<tr><td colspan="7" class="text-center py-4" style="color:var(--muted)">No teachers found</td></tr>`;
            renderPagination('teachersPagination');
            return;
        }

        tableBody.innerHTML = slice.map((t, idx) => `
            <tr>
                <td>${start + idx + 1}</td>
                <td><strong>${t.name}</strong></td>
                <td>${t.email}</td>
                <td>${t.qualification}</td>
                <td>${t.experience} yrs</td>
                <td>
                    <div class="d-flex gap-1 flex-wrap">
                        <button class="btn-action btn-view view-teacher-btn" data-id="${t.id}"><i class="fa-solid fa-eye"></i> View</button>
                        <button class="btn-action btn-edit edit-teacher-btn" data-id="${t.id}"><i class="fa-solid fa-pen"></i> Edit</button>
                        <button class="btn-action btn-delete delete-teacher-btn" data-id="${t.id}"><i class="fa-solid fa-trash"></i> Delete</button>
                    </div>
                </td>
            </tr>`).join('');

        renderPagination('teachersPagination');
    };

    const renderPagination = (containerId) => {
        const container = document.getElementById(containerId);
        if (!container) return;
        const tp = totalPages();
        // always show pagination even for 1 page

        let html = `<nav><ul class="pagination pagination-sm mb-0 flex-wrap">`;
        html += `<li class="page-item ${currentPage===1?'disabled':''}">
                    <a class="page-link" href="#" data-page="${currentPage-1}">&laquo;</a></li>`;
        for (let p = 1; p <= tp; p++) {
            html += `<li class="page-item ${p===currentPage?'active':''}">
                        <a class="page-link" href="#" data-page="${p}">${p}</a></li>`;
        }
        html += `<li class="page-item ${currentPage===tp?'disabled':''}">
                    <a class="page-link" href="#" data-page="${currentPage+1}">&raquo;</a></li>`;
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

    // ---- Load all teachers ----
    const loadTeachers = async () => {
        tableBody.innerHTML = `<tr><td colspan="7" class="text-center py-3" style="color:var(--muted)"><i class="fa-solid fa-spinner fa-spin me-2"></i>Loading...</td></tr>`;
        try {
            const res = await fetch('/admin/teachers/data');
            const result = await res.json();
            allTeachers = result.success ? (result.data || []) : [];
            filteredTeachers = [...allTeachers]; // 🔥 important
            currentPage = 1;
            renderPage();
        } catch (e) {
            tableBody.innerHTML = `<tr><td colspan="7" class="text-center py-4 text-danger">Error loading teachers</td></tr>`;
        }
    };

   const searchInput = document.getElementById('teacherSearch');

    if (searchInput) {
        searchInput.addEventListener('input', function () {

            const value = this.value.toLowerCase();

            filteredTeachers = allTeachers.filter(t =>
                t.name.toLowerCase().includes(value)
            );

            currentPage = 1;
            renderPage();
        });
    }

    // ---- View ----
    const viewTeacher = async (id) => {
        try {
            const res = await fetch(`/admin/teachers/get/${id}`);
            const result = await res.json();
            if (!result.success) return alert(result.message);
            const t = result.data;
            const photo = t.photo
                ? `<img src="/static/uploads/${t.photo}" style="width:80px;height:80px;border-radius:50%;object-fit:cover;border:2px solid var(--border)">`
                : `<div style="width:80px;height:80px;border-radius:50%;background:var(--blue-soft);display:flex;align-items:center;justify-content:center;font-size:28px;color:var(--blue)"><i class="fa-solid fa-user"></i></div>`;
            document.getElementById('viewTeacherBody').innerHTML = `
                <div class="text-center mb-3">${photo}</div>
                <div class="detail-row"><span class="detail-label">Full Name</span><span class="detail-value">${t.name}</span></div>
                <div class="detail-row"><span class="detail-label">Email</span><span class="detail-value">${t.email}</span></div>
                <div class="detail-row"><span class="detail-label">Phone</span><span class="detail-value">${t.phone}</span></div>
                <div class="detail-row"><span class="detail-label">Qualification</span><span class="detail-value">${t.qualification}</span></div>
                <div class="detail-row"><span class="detail-label">Experience</span><span class="detail-value">${t.experience} years</span></div>
                <div class="detail-row"><span class="detail-label">Address</span><span class="detail-value">${t.address}</span></div>`;
            viewTeacherModal.show();
        } catch (e) { alert('Unable to load teacher details'); }
    };

    // ---- Edit ----
    const editTeacher = async (id) => {
        try {
            const res = await fetch(`/admin/teachers/get/${id}`);
            const result = await res.json();
            if (!result.success) return alert(result.message);
            const t = result.data;
            document.getElementById('teacherId').value = t.id;
            document.getElementById('teacherName').value = t.name;
            document.getElementById('teacherEmail').value = t.email;
            document.getElementById('teacherPhone').value = t.phone;
            document.getElementById('teacherQualification').value = t.qualification;
            document.getElementById('teacherExperience').value = t.experience;
            document.getElementById('teacherAddress').value = t.address;
            document.getElementById('teacherModalTitle').textContent = 'Edit Teacher';
            teacherModal.show();
        } catch (e) { alert('Unable to fetch teacher details'); }
    };

    // ---- Delete ----
    const deleteTeacher = async (id) => {
        if (!confirm('Delete this teacher? This cannot be undone.')) return;
        try {
            const res = await fetch(`/admin/teachers/delete/${id}`, { method: 'DELETE' });
            const result = await res.json();
            alert(result.message);
            if (result.success) loadTeachers();
        } catch (e) { alert('Unable to delete teacher'); }
    };

    openAddBtn.addEventListener('click', () => { resetForm(); teacherModal.show(); });

    teacherForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        try {
            const res = await fetch('/admin/teachers/save', { method: 'POST', body: new FormData(teacherForm) });
            const result = await res.json();
            alert(result.message);
            if (result.success) { teacherModal.hide(); resetForm(); loadTeachers(); }
        } catch (e) { alert('Unable to save teacher'); }
    });

    tableBody.addEventListener('click', (e) => {
        const view = e.target.closest('.view-teacher-btn');
        const edit = e.target.closest('.edit-teacher-btn');
        const del  = e.target.closest('.delete-teacher-btn');
        if (view) viewTeacher(view.dataset.id);
        if (edit) editTeacher(edit.dataset.id);
        if (del)  deleteTeacher(del.dataset.id);
    });

    loadTeachers();
});


