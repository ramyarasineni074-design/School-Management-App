// Assignments — no View button, Edit+Delete only, pagination
document.addEventListener('DOMContentLoaded', () => {
    const assignModal  = new bootstrap.Modal(document.getElementById('assignModal'));
    const assignForm   = document.getElementById('assignmentForm');
    const tableBody    = document.getElementById('assignmentsTableBody');


    let allAssignments = [];
    let filteredAssignments=[];
    let currentPage = 1;

    const resetForm = () => {
        assignForm.reset();
        document.getElementById('assignmentId').value = '';
        document.getElementById('assignModalTitle').textContent = 'Assign Teacher';
    };

    const loadDropdowns = async () => {
        try {
            const [tRes, cRes, sRes] = await Promise.all([
                fetch('/admin/teachers/data'), fetch('/admin/classes/data'), fetch('/admin/subjects/data')
            ]);
            const [tResult, cResult, sResult] = await Promise.all([tRes.json(), cRes.json(), sRes.json()]);
            const teacherSel = document.getElementById('assignmentTeacherId');
            const classSel   = document.getElementById('assignmentClassId');
            const subjectSel = document.getElementById('assignmentSubjectId');
            if (tResult.success)
                teacherSel.innerHTML = `<option value="">Select Teacher</option>` + tResult.data.map(t => `<option value="${t.id}">${t.name}</option>`).join('');
            if (cResult.success)
                classSel.innerHTML = `<option value="">Select Class</option>` + cResult.data.map(c => `<option value="${c.id}">${c.class_name}</option>`).join('');
            if (sResult.success)
                subjectSel.innerHTML = `<option value="">Select Subject</option>` + sResult.data.map(s => `<option value="${s.id}">${s.subject_name}</option>`).join('');
        } catch (e) { console.error('Dropdown load error', e); }
    };

    const totalPages = () => Math.max(1, Math.ceil(filteredAssignments.length / PAGE_SIZE));

    const renderPage = () => {
        const start = (currentPage - 1) * PAGE_SIZE;
        const slice = filteredAssignments.slice(start, start + PAGE_SIZE);
        if (!slice.length) {
            tableBody.innerHTML = `<tr><td colspan="5" class="text-center py-4" style="color:var(--muted)">No assignments found</td></tr>`;
            renderPagination('assignmentsPagination');
            return;
        }
        tableBody.innerHTML = slice.map((a, idx) => `
            <tr>
                <td>${start + idx + 1}</td>
                <td><strong>${a.teacher_name}</strong></td>
                <td>${a.class_name}</td>
                <td>${a.subject_name}</td>
                <td>
                    <div class="d-flex gap-1 flex-wrap">
                        <button class="btn-action btn-edit edit-assign-btn" data-id="${a.id}"><i class="fa-solid fa-pen"></i> Edit</button>
                        <button class="btn-action btn-delete delete-assign-btn" data-id="${a.id}"><i class="fa-solid fa-trash"></i> Delete</button>
                    </div>
                </td>
            </tr>`).join('');
        renderPagination('assignmentsPagination');
    };

    const renderPagination = (containerId) => {
        const container = document.getElementById(containerId);
        if (!container) return;
        const tp = totalPages();
        // always show pagination
        let html = `<nav><ul class="pagination pagination-sm mb-0 flex-wrap">`;
        html += `<li class="page-item ${currentPage===1?'disabled':''}"><a class="page-link" href="#" data-page="${currentPage-1}">&laquo;</a></li>`;
        for (let p = 1; p <= tp; p++) html += `<li class="page-item ${p===currentPage?'active':''}"><a class="page-link" href="#" data-page="${p}">${p}</a></li>`;
        html += `<li class="page-item ${currentPage===tp?'disabled':''}"><a class="page-link" href="#" data-page="${currentPage+1}">&raquo;</a></li></ul></nav>`;
        container.innerHTML = html;
        container.querySelectorAll('[data-page]').forEach(a => {
            a.addEventListener('click', (e) => {
                e.preventDefault();
                const p = parseInt(a.dataset.page);
                if (p >= 1 && p <= tp) { currentPage = p; renderPage(); }
            });
        });
    };

    const loadAssignments = async () => {
        tableBody.innerHTML = `<tr><td colspan="5" class="text-center py-3" style="color:var(--muted)"><i class="fa-solid fa-spinner fa-spin me-2"></i>Loading...</td></tr>`;
        try {
            const res = await fetch('/admin/assign-teachers/data');
            const result = await res.json();
            allAssignments = result.success ? (result.data || []) : [];
            filteredAssignments=[...allAssignments]
            currentPage = 1;
            renderPage();
        } catch (e) {
            tableBody.innerHTML = `<tr><td colspan="5" class="text-center py-4 text-danger">Error loading assignments</td></tr>`;
        }
    };

    const searchInput = document.getElementById('teacherSearch');

    if (searchInput) {
        searchInput.addEventListener('input', function () {

            const value = this.value.toLowerCase();

            filteredAssignments = allAssignments.filter(t =>
                t.teacher_name.toLowerCase().includes(value)
            );

            currentPage = 1;
            renderPage();
        });
    }

    document.getElementById('openAddAssignBtn').addEventListener('click', () => { resetForm(); assignModal.show(); });

    assignForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        try {
            const res = await fetch('/admin/assign-teachers/save', { method: 'POST', body: new FormData(assignForm) });
            const result = await res.json();
            alert(result.message);
            if (result.success) { assignModal.hide(); resetForm(); loadAssignments(); }
        } catch (e) { alert('Unable to save assignment'); }
    });

    tableBody.addEventListener('click', async (e) => {
        const edit = e.target.closest('.edit-assign-btn');
        const del  = e.target.closest('.delete-assign-btn');
        if (edit) {
            try {
                const res = await fetch(`/admin/assign-teachers/get/${edit.dataset.id}`);
                const result = await res.json();
                if (!result.success) return alert(result.message);
                const a = result.data;
                document.getElementById('assignmentId').value = a.id;
                document.getElementById('assignmentTeacherId').value = a.teacher_id;
                document.getElementById('assignmentClassId').value = a.class_id;
                document.getElementById('assignmentSubjectId').value = a.subject_id;
                document.getElementById('assignModalTitle').textContent = 'Edit Assignment';
                assignModal.show();
            } catch (e) { alert('Error loading assignment'); }
        }
        if (del) {
            if (!confirm('Delete this assignment?')) return;
            try {
                const res = await fetch(`/admin/assign-teachers/delete/${del.dataset.id}`, { method: 'DELETE' });
                const result = await res.json();
                alert(result.message);
                if (result.success) loadAssignments();
            } catch (e) { alert('Error deleting assignment'); }
        }
    });

    loadDropdowns();
    loadAssignments();
});
