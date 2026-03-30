// Subjects — no View button, Edit+Delete only, pagination
document.addEventListener('DOMContentLoaded', () => {
    const subjectModal = new bootstrap.Modal(document.getElementById('subjectModal'));
    const subjectForm  = document.getElementById('subjectForm');
    const tableBody    = document.getElementById('subjectsTableBody');

   
    let allSubjects = [];
    let currentPage = 1;

    const resetForm = () => {
        subjectForm.reset();
        document.getElementById('subjectId').value = '';
        document.getElementById('subjectModalTitle').textContent = 'Add Subject';
    };

    const totalPages = () => Math.max(1, Math.ceil(allSubjects.length / PAGE_SIZE));

    const renderPage = () => {
        const start = (currentPage - 1) * PAGE_SIZE;
        const slice = allSubjects.slice(start, start + PAGE_SIZE);
        if (!slice.length) {
            tableBody.innerHTML = `<tr><td colspan="3" class="text-center py-4" style="color:var(--muted)">No subjects found</td></tr>`;
            renderPagination('subjectsPagination');
            return;
        }
        tableBody.innerHTML = slice.map((s, idx) => `
            <tr>
                <td>${start + idx + 1}</td>
                <td><strong>${s.subject_name}</strong></td>
                <td>
                    <div class="d-flex gap-1">
                        <button class="btn-action btn-edit edit-subject-btn" data-id="${s.id}"><i class="fa-solid fa-pen"></i> Edit</button>
                    </div>
                </td>
            </tr>`).join('');
        renderPagination('subjectsPagination');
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

    const loadSubjects = async () => {
        tableBody.innerHTML = `<tr><td colspan="3" class="text-center py-3" style="color:var(--muted)"><i class="fa-solid fa-spinner fa-spin me-2"></i>Loading...</td></tr>`;
        try {
            const res = await fetch('/admin/subjects/data');
            const result = await res.json();
            allSubjects = result.success ? (result.data || []) : [];
            currentPage = 1;
            renderPage();
        } catch (e) {
            tableBody.innerHTML = `<tr><td colspan="3" class="text-center py-4 text-danger">Error</td></tr>`;
        }
    };

    document.getElementById('openAddSubjectBtn').addEventListener('click', () => { resetForm(); subjectModal.show(); });

    subjectForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        try {
            const res = await fetch('/admin/subjects/save', { method: 'POST', body: new FormData(subjectForm) });
            const result = await res.json();
            alert(result.message);
            if (result.success) { subjectModal.hide(); resetForm(); loadSubjects(); }
        } catch (e) { alert('Unable to save subject'); }
    });

    tableBody.addEventListener('click', async (e) => {
        const edit = e.target.closest('.edit-subject-btn');
        const del  = e.target.closest('.delete-subject-btn');
        if (edit) {
            try {
                const res = await fetch(`/admin/subjects/get/${edit.dataset.id}`);
                const result = await res.json();
                if (!result.success) return alert(result.message);
                document.getElementById('subjectId').value = result.data.id;
                document.getElementById('subjectName').value = result.data.subject_name;
                document.getElementById('subjectModalTitle').textContent = 'Edit Subject';
                subjectModal.show();
            } catch (e) { alert('Error loading subject'); }
        }
    });

    loadSubjects();
});
