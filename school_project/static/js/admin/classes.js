// Classes — no View button, Edit+Delete only, pagination
document.addEventListener('DOMContentLoaded', () => {
    const classModal  = new bootstrap.Modal(document.getElementById('classModal'));
    const classForm   = document.getElementById('classForm');
    const tableBody   = document.getElementById('classesTableBody');

    
    let allClasses = [];
    let currentPage = 1;

    const resetForm = () => {
        classForm.reset();
        document.getElementById('classId').value = '';
        document.getElementById('classModalTitle').textContent = 'Add Class';
    };

    const totalPages = () => Math.max(1, Math.ceil(allClasses.length / PAGE_SIZE));

    const renderPage = () => {
        const start = (currentPage - 1) * PAGE_SIZE;
        const slice = allClasses.slice(start, start + PAGE_SIZE);
        if (!slice.length) {
            tableBody.innerHTML = `<tr><td colspan="3" class="text-center py-4" style="color:var(--muted)">No classes found</td></tr>`;
            renderPagination('classesPagination');
            return;
        }
        tableBody.innerHTML = slice.map((c, idx) => `
            <tr>
                <td>${start + idx + 1}</td>
                <td><strong>${c.class_name}</strong></td>
                <td>
                    <div class="d-flex gap-1">
                        <button class="btn-action btn-edit edit-class-btn" data-id="${c.id}"><i class="fa-solid fa-pen"></i> Edit</button>
                    </div>
                </td>
            </tr>`).join('');
        renderPagination('classesPagination');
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

    const loadClasses = async () => {
        tableBody.innerHTML = `<tr><td colspan="3" class="text-center py-3" style="color:var(--muted)"><i class="fa-solid fa-spinner fa-spin me-2"></i>Loading...</td></tr>`;
        try {
            const res = await fetch('/admin/classes/data');
            const result = await res.json();
            allClasses = result.success ? (result.data || []) : [];
            currentPage = 1;
            renderPage();
        } catch (e) {
            tableBody.innerHTML = `<tr><td colspan="3" class="text-center py-4 text-danger">Error</td></tr>`;
        }
    };

    document.getElementById('openAddClassBtn').addEventListener('click', () => { resetForm(); classModal.show(); });

    classForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        try {
            const res = await fetch('/admin/classes/save', { method: 'POST', body: new FormData(classForm) });
            const result = await res.json();
            alert(result.message);
            if (result.success) { classModal.hide(); resetForm(); loadClasses(); }
        } catch (e) { alert('Unable to save class'); }
    });

    tableBody.addEventListener('click', async (e) => {
        const edit = e.target.closest('.edit-class-btn');
        const del  = e.target.closest('.delete-class-btn');
        if (edit) {
            try {
                const res = await fetch(`/admin/classes/get/${edit.dataset.id}`);
                const result = await res.json();
                if (!result.success) return alert(result.message);
                document.getElementById('classId').value = result.data.id;
                document.getElementById('className').value = result.data.class_name;
                document.getElementById('classModalTitle').textContent = 'Edit Class';
                classModal.show();
            } catch (e) { alert('Error loading class'); }
        }
    });

    loadClasses();
});
