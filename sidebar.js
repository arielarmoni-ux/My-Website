const baseURL = window.location.origin;
const cacheBuster = Math.floor(Date.now() / 86400000);

// נתונים נטענים פעם אחת ומשותפים בין הסיידבר לדף.
// cache: 'no-cache' – הדפדפן בודק בכל ביקור אם הקובץ השתנה (תשובה קצרה אם לא), כך ששינויים מופיעים מיד.
// list.txt קובע את הרשימה והסדר. projects.json (נבנה ע"י tools/build_index.py)
// נותן כותרות ומידות תמונות בבקשה אחת. פרויקט שחסר ב-projects.json נטען כמו קודם מ-info.txt.
window.portfolioData = (async () => {
    try {
        const [listRes, indexRes] = await Promise.all([
            fetch(`${baseURL}/list.txt?v=${cacheBuster}`, { cache: 'no-cache' }),
            fetch(`${baseURL}/projects.json?v=${cacheBuster}`, { cache: 'no-cache' }).catch(() => null)
        ]);
        if (!listRes.ok) return { folders: [], projects: [] };

        const folders = (await listRes.text()).split(/\r?\n/).map(f => f.trim()).filter(f => f !== "");

        let index = {};
        if (indexRes && indexRes.ok) {
            try {
                const data = await indexRes.json();
                (data.projects || []).forEach(p => { index[p.folder] = p; });
            } catch { index = {}; }
        }

        const projects = await Promise.all(folders.map(async (f) => {
            if (index[f]) return { folder: f, title: index[f].title, sizes: index[f].sizes };
            try {
                const iR = await fetch(`${baseURL}/images/${f}/info.txt?v=${cacheBuster}`, { cache: 'no-cache' });
                const title = iR.ok ? (await iR.text()).split('\n')[0].trim() : f;
                return { folder: f, title };
            } catch {
                return { folder: f, title: f };
            }
        }));

        return { folders, projects };
    } catch (e) {
        console.error("Portfolio data error:", e);
        return { folders: [], projects: [] };
    }
})();

async function injectSidebar() {
    if (document.getElementById('side-nav')) return;

    document.body.insertAdjacentHTML('afterbegin', `
    <nav id="side-nav">
        <div class="project-index-title">Project Index</div>
        <div id="side-project-list" class="project-list-nav"></div>
    </nav>`);

    const projectsBtn = document.getElementById('projects-trigger');
    if (projectsBtn) {
        projectsBtn.setAttribute('role', 'button');
        projectsBtn.setAttribute('tabindex', '0');
        projectsBtn.setAttribute('aria-expanded', 'false');
        const toggle = (e) => {
            e.stopPropagation();
            const open = document.body.classList.toggle('nav-open');
            projectsBtn.setAttribute('aria-expanded', String(open));
        };
        projectsBtn.onclick = toggle;
        projectsBtn.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(e); }
        });
    }

    document.addEventListener('click', (e) => {
        if (document.body.classList.contains('nav-open') && !e.target.closest('#side-nav')) {
            document.body.classList.remove('nav-open');
            if (projectsBtn) projectsBtn.setAttribute('aria-expanded', 'false');
        }
    });

    try {
        const { projects } = await window.portfolioData;
        const sideList = document.getElementById('side-project-list');
        if (!sideList) return;

        const fragment = document.createDocumentFragment();
        projects.forEach(({ folder, title }) => {
            const a = document.createElement('a');
            a.href = `project.html?folder=${folder}`;
            a.textContent = title;
            fragment.appendChild(a);
        });
        sideList.appendChild(fragment);

    } catch (e) { console.error("Sidebar error:", e); }
}

injectSidebar();
