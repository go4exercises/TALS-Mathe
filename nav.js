// ─────────────────────────────────────────────────────────────
//  Mathe begreifbar — Shared Navigation (nav.js)
//  Version 2.0 · RLP-2030-Struktur 1:1 (31 Teilgebiete)
//
//  Einbindung: <script src="../nav.js"></script> (von Themenseiten)
//              <script src="nav.js"></script>    (von index.html)
//  Aufruf:     buildNav({ bereich, id, kapitelNr, kapitelTitel, prev, next, homepage })
// ─────────────────────────────────────────────────────────────

const SITE = {
  grundlagen: [
    { id:'g1-1', nr:'1.1', titel:'Grundlagen', url:'grundlagen/g1-1-grundlagen.html' },
    { id:'g1-2', nr:'1.2', titel:'Zahlen und zugehörige Grundoperationen', url:'grundlagen/g1-2-zahlen-grundoperationen.html' },
    { id:'g1-3', nr:'1.3', titel:'Grundoperationen mit algebraischen Termen', url:'grundlagen/g1-3-algebraische-terme.html' },
    { id:'g1-4', nr:'1.4', titel:'Zehnerpotenzen und Quadratwurzeln', url:'grundlagen/g1-4-zehnerpotenzen-quadratwurzeln.html' },
    { id:'g2-1', nr:'2.1', titel:'Grundlagen', url:'grundlagen/g2-1-grundlagen.html' },
    { id:'g2-2a', nr:'2.2a', titel:'Lineare Gleichungen', url:'grundlagen/g2-2a-lineare-gleichungen.html' },
    { id:'g2-2b', nr:'2.2b', titel:'Quadratische Gleichungen', url:'grundlagen/g2-2b-quadratische-gleichungen.html' },
    { id:'g2-3', nr:'2.3', titel:'Lineare Gleichungssysteme', url:'grundlagen/g2-3-lineare-gleichungssysteme.html' },
    { id:'g2-M', nr:'2.M', titel:'Textaufgaben modellieren', url:'grundlagen/g2-modellieren.html' },
    { id:'g3-1', nr:'3.1', titel:'Grundlagen', url:'grundlagen/g3-1-grundlagen.html' },
    { id:'g3-2', nr:'3.2', titel:'Lineare Funktionen', url:'grundlagen/g3-2-lineare-funktionen.html' },
    { id:'g3-3', nr:'3.3', titel:'Quadratische Funktionen', url:'grundlagen/g3-3-quadratische-funktionen.html' },
    { id:'g4-0', nr:'4.0', titel:'Praxisbeispiel BM2-Klasse', url:'grundlagen/g4-0-praxisbeispiel-bm2-klasse.html' },
    { id:'g4-1', nr:'4.1', titel:'Grundlagen', url:'grundlagen/g4-1-grundlagen.html' },
    { id:'g4-2', nr:'4.2', titel:'Diagramme', url:'grundlagen/g4-2-diagramme.html' },
    { id:'g4-3', nr:'4.3', titel:'Masszahlen', url:'grundlagen/g4-3-masszahlen.html' },
    { id:'g5-1', nr:'5.1', titel:'Grundlagen', url:'grundlagen/g5-1-grundlagen.html' },
    { id:'g5-2a', nr:'5.2a', titel:'Dreiecke', url:'grundlagen/g5-2a-dreiecke.html' },
    { id:'g5-2b', nr:'5.2b', titel:'Vierecke', url:'grundlagen/g5-2b-vierecke.html' },
    { id:'g5-2c', nr:'5.2c', titel:'Kreis und Kreisteile', url:'grundlagen/g5-2c-kreis-und-kreisteile.html' },
    { id:'g5-2d', nr:'5.2d', titel:'Zentrische Streckung und Ähnlichkeit', url:'grundlagen/g5-2d-zentrische-streckung-aehnlichkeit.html' },
    { id:'g5-3', nr:'5.3', titel:'Trigonometrische Berechnungen', url:'grundlagen/g5-3-trigonometrische-berechnungen.html' },
    { id:'g5-4', nr:'5.4', titel:'Einheitskreis', url:'grundlagen/g5-4-einheitskreis.html' },
    { id:'g5-5', nr:'5.5', titel:'Trigonometrische Gleichungen', url:'grundlagen/g5-5-trigonometrische-gleichungen.html' },
  ],
  schwerpunkt: [
    { id:'s1-1', nr:'1.1', titel:'Grundlagen', url:'schwerpunkt/s1-1-grundlagen.html' },
    { id:'s1-2', nr:'1.2', titel:'Potenzen', url:'schwerpunkt/s1-2-potenzen.html' },
    { id:'s1-3', nr:'1.3', titel:'Logarithmen', url:'schwerpunkt/s1-3-logarithmen.html' },
    { id:'s2-1', nr:'2.1', titel:'Grundlagen', url:'schwerpunkt/s2-1-grundlagen.html' },
    { id:'s2-2a', nr:'2.2a', titel:'Potenz-, Wurzel- und rationale Gleichungen', url:'schwerpunkt/s2-2a-potenz-wurzel-rationale-gleichungen.html' },
    { id:'s2-2b', nr:'2.2b', titel:'Exponential- und logarithmische Gleichungen', url:'schwerpunkt/s2-2b-exponential-logarithmische-gleichungen.html' },
    { id:'s2-2c', nr:'2.2c', titel:'Betrags- und Polynomgleichungen, Ungleichungen', url:'schwerpunkt/s2-2c-betrag-polynom-ungleichungen.html' },
    { id:'s3-1', nr:'3.1', titel:'Grundlagen', url:'schwerpunkt/s3-1-grundlagen.html' },
    { id:'s3-2a', nr:'3.2a', titel:'Potenzfunktionen', url:'schwerpunkt/s3-2a-potenzfunktionen.html' },
    { id:'s3-2b', nr:'3.2b', titel:'Wurzelfunktionen', url:'schwerpunkt/s3-2b-wurzelfunktionen.html' },
    { id:'s3-3', nr:'3.3', titel:'Polynomfunktionen', url:'schwerpunkt/s3-3-polynomfunktionen.html' },
    { id:'s3-4a', nr:'3.4a', titel:'Exponentialfunktionen', url:'schwerpunkt/s3-4a-exponentialfunktionen.html' },
    { id:'s3-4b', nr:'3.4b', titel:'Logarithmusfunktionen', url:'schwerpunkt/s3-4b-logarithmusfunktionen.html' },
    { id:'s3-5', nr:'3.5', titel:'Trigonometrische Funktionen', url:'schwerpunkt/s3-5-trigonometrische-funktionen.html' },
    { id:'s3-6', nr:'3.6', titel:'Betragsfunktionen', url:'schwerpunkt/s3-6-betragsfunktionen.html' },
    { id:'s4-1', nr:'4.1', titel:'Grundlagen', url:'schwerpunkt/s4-1-grundlagen.html' },
    { id:'s4-2a', nr:'4.2a', titel:'Prismen und Zylinder', url:'schwerpunkt/s4-2a-prismen-zylinder.html' },
    { id:'s4-2b', nr:'4.2b', titel:'Pyramiden, Kegel und Stümpfe', url:'schwerpunkt/s4-2b-pyramiden-kegel-stuempfe.html' },
    { id:'s4-2c', nr:'4.2c', titel:'Kugel und zusammengesetzte Körper', url:'schwerpunkt/s4-2c-kugel.html' },
    { id:'s4-3a', nr:'4.3a', titel:'Vektorbegriff und Komponenten', url:'schwerpunkt/s4-3a-vektorbegriff-komponenten.html' },
    { id:'s4-3b', nr:'4.3b', titel:'Skalarprodukt', url:'schwerpunkt/s4-3b-skalarprodukt.html' },
    { id:'s4-3c', nr:'4.3c', titel:'Geraden', url:'schwerpunkt/s4-3c-geraden.html' },
    { id:'s4-3d', nr:'4.3d', titel:'Ebenen', url:'schwerpunkt/s4-3d-ebenen.html' },
  ]
};

// Lerngebiet-Gruppen für die Dropdown-Anzeige
const GROUPS = {
  grundlagen: [
    { nr:'1', titel:'Arithmetik/Algebra', ids:['g1-1', 'g1-2', 'g1-3', 'g1-4'] },
    { nr:'2', titel:'Gleichungen, Ungleichungen und Gleichungssysteme', ids:['g2-1', 'g2-2a', 'g2-2b', 'g2-3', 'g2-M'] },
    { nr:'3', titel:'Funktionen', ids:['g3-1', 'g3-2', 'g3-3'] },
    { nr:'4', titel:'Datenanalyse', ids:['g4-0', 'g4-1', 'g4-2', 'g4-3'] },
    { nr:'5', titel:'Geometrie', ids:['g5-1', 'g5-2a', 'g5-2b', 'g5-2c', 'g5-2d', 'g5-3', 'g5-4', 'g5-5'] }
  ],
  schwerpunkt: [
    { nr:'1', titel:'Arithmetik/Algebra', ids:['s1-1', 's1-2', 's1-3'] },
    { nr:'2', titel:'Gleichungen', ids:['s2-1', 's2-2a', 's2-2b', 's2-2c'] },
    { nr:'3', titel:'Funktionen', ids:['s3-1', 's3-2a', 's3-2b', 's3-3', 's3-4a', 's3-4b', 's3-5', 's3-6'] },
    { nr:'4', titel:'Geometrie', ids:['s4-1', 's4-2a', 's4-2b', 's4-2c', 's4-3a', 's4-3b', 's4-3c', 's4-3d'] }
  ]
};

function buildNav(cfg) {
  // cfg = { bereich, id, kapitelNr, kapitelTitel, prev, next, homepage }
  window.__navCfg = cfg;   // Damit buildToC kapitelNr/prev/next nutzen kann.
  const prefix    = cfg.homepage ? '' : '../';
  const indexHref = cfg.homepage ? 'index.html' : '../index.html';

  // Lookup: id → page-Objekt (für Dropdown-Highlight)
  const pageById = {};
  [...SITE.grundlagen, ...SITE.schwerpunkt].forEach(p => pageById[p.id] = p);

  // Dropdown-HTML mit Lerngebiet-Gruppierung
  function renderDropdown(bereich, ddId) {
    const groups = GROUPS[bereich];
    return groups.map(g => {
      const items = g.ids.map(id => {
        const p = pageById[id];
        return `<a href="${prefix}${p.url}" class="${p.id===cfg.id?'dd-aktiv':''}">
          <span class="dd-nr">${p.nr}</span>
          <span class="dd-tit">${p.titel}</span>
        </a>`;
      }).join('');
      return `<div class="dd-gruppe">
        <div class="dd-gruppe-titel">${g.nr} · ${g.titel}</div>
        ${items}
      </div>`;
    }).join('');
  }

  // Mobile-Nav: je Lerngebiet eine Klappe — nur die des aktuellen Kapitels
  // startet offen, damit das Menü nicht wieder als 55-zeilige Liste aufgeht.
  function renderMobileGroup(bereich) {
    const groups = GROUPS[bereich];
    return groups.map(g => {
      const items = g.ids.map(id => {
        const p = pageById[id];
        return `<a href="${prefix}${p.url}" class="${p.id===cfg.id?'mn-aktiv':''}">${p.nr} · ${p.titel}</a>`;
      }).join('');
      return `<details class="mn-lg"${g.ids.indexOf(cfg.id) !== -1 ? ' open' : ''}>
        <summary>${g.nr} · ${g.titel}</summary>
        <div class="mn-lg-body">${items}</div>
      </details>`;
    }).join('');
  }

  // Welche Sektion beim Öffnen aufgeklappt ist: genau der Bereich der aktuellen
  // Seite, auf Glossar/Formelsammlung «Nachschlagen». Beide Bereiche werden
  // gleich behandelt — auf der Startseite und den übrigen Seiten bleibt alles
  // zu und wird erst per Klick geöffnet.
  const refAktiv = (cfg.id === 'glossar' || cfg.id === 'kompetenzen' || cfg.id === 'formeln' ||
                    cfg.id === 'clips' || cfg.id === 'leitprogramme' || cfg.id === 'lernpfade' ||
                    cfg.id === 'simulationen' || cfg.id === 'werkzeuge' ||
                    cfg.id === 'praesentationen');
  const spOffen  = (cfg.bereich === 'schwerpunkt');
  const glOffen  = (cfg.bereich === 'grundlagen');

  // ── META-DROPDOWN-INHALTE (Autor, Ausblick, Lizenz) ──
  // Drei kleine Info-Panels rechts im Header, auf jeder Seite identisch.
  const metaAnleitungHTML = `
    <div class="meta-titel">So funktioniert begreifbar.ch</div>
    <p>Welches Lehrmittel passt, womit du lernst und übst und wie sich alles im Unterricht einsetzen lässt:
       <a href="https://begreifbar.ch/anleitung/#lernen" target="_blank" rel="noopener" class="meta-link">Anleitung ansehen ↗</a></p>`;

  const metaAutorHTML = `
    <div class="meta-titel">Autor</div>
    <img class="meta-portrait" src="${prefix}autor.jpg" width="112" height="112" loading="lazy"
         alt="Porträt von Raphael Arnold Kohler (Aquarell)">
    <p><strong>Autor:</strong> Raphael Arnold Kohler, Elektroingenieur und BM-Fachlehrperson
       für Mathematik und Physik mit über 30 Jahren Unterrichtserfahrung.</p>
    <p>Mathe begreifbar ist ein unabhängiges, kostenlos zugängliches Lernangebot für die Sek II,
       ausgerichtet auf den Rahmenlehrplan der Berufsmaturität Gruppe Technik, Architektur,
       Life Sciences (RLP-BM 2030, TALS). Es ergänzt Unterricht und Lehrmittel, ersetzt sie
       aber nicht. Das Angebot ist <strong>keine offizielle Publikation</strong> des SBFI,
       eines Kantons, einer Schule oder einer Prüfungsorganisation.</p>
    <p>Bei der Erstellung und technischen Umsetzung wurden KI-Werkzeuge eingesetzt.
       Alle veröffentlichten Inhalte werden redaktionell geprüft; die Verantwortung
       für die Veröffentlichung liegt bei Raphael Arnold Kohler.</p>`;

  const metaAusblickHTML = `
    <div class="meta-titel">Ausblick</div>
    <div class="meta-sub">Erstellt</div>
    <ul>
      <li>Grundlagenfach vollständig (23 Themenseiten und ein Praxisbeispiel, Lerngebiete 1–5)</li>
      <li>Schwerpunktfach vollständig (23 Themenseiten, Lerngebiete 1–4, inkl. Ergänzungen 3.6 und 4.3d)</li>
      <li>Je Themenseite: interaktive Animationen, Aufgaben, Zusammenfassung, Druckseiten, Anki-Deck und externe Ressourcen</li>
      <li>Zu allen Themen: Leitprogramme und Clips</li>
      <li>Präsentationen, Werkzeuge (mit 40 Kurzserien) und Simulationen</li>
      <li><a href="${prefix}lernpfade.html" class="meta-link">Lernpfade</a>: Übungsaufgaben zu einem Teilgebiet in vier Stufen mit Lösungsweg und Aufgabenblatt, zu allen Teilgebieten</li>
      <li>Nachschlagen: Glossar, Formelsammlung und Kompetenzmatrix mit Selbsteinschätzung</li>
      <li>Schwesterprojekt: <a href="https://physik.begreifbar.ch/" target="_blank" rel="noopener" class="meta-link">Physik begreifbar</a> — gleicher Aufbau für das Fach Physik</li>
    </ul>
    <div class="meta-sub">Ideen für den Ausbau</div>
    <ul>
      <li>Englische Übersetzung für Immersionsunterricht</li>
      <li>Kapitelweise Moodle-Fragesammlungen</li>
      <li>Animierte Lösungen zu alten BM-Abschlussprüfungen</li>
      <li>Erweiterung für die Vorbereitung auf die Passerelle und die eidgenössische Maturitätsprüfung</li>
    </ul>`;

  const metaLizenzHTML = `
    <div class="meta-titel">Lizenz</div>
    <p><strong>Autor:</strong> Raphael Arnold Kohler. Soweit nicht anders angegeben, stehen
       die von ihm erstellten Lerninhalte unter der Lizenz <strong>Creative Commons
       Namensnennung – Nicht kommerziell 4.0 International (CC BY-NC 4.0)</strong>.</p>
    <p>Die Inhalte dürfen für nicht-kommerzielle Zwecke geteilt und bearbeitet werden.
       Dabei sind Raphael Arnold Kohler als Urheber zu nennen, die Lizenz zu verlinken
       und Änderungen kenntlich zu machen. Inhalte Dritter und verlinkte externe
       Angebote unterliegen ihren eigenen Rechten und Nutzungsbedingungen.</p>
    <p><em>Empfohlene Namensnennung:</em> Raphael Arnold Kohler, Mathe begreifbar,
       https://mathe.begreifbar.ch/, CC BY-NC 4.0.</p>
    <p><a href="https://creativecommons.org/licenses/by-nc/4.0/deed.de" target="_blank" rel="noopener" class="meta-link">
       → Lizenztext (CC BY-NC 4.0)</a></p>
    <p><a href="https://github.com/go4exercises/TALS-Mathe" target="_blank" rel="noopener" class="meta-link">
       → Quelltext und Inhalte des Lehrmittels (GitHub)</a></p>`;

  // ── HEADER ──────────────────────────────────────────────────
  const headerHTML = `
<header class="site-hdr">
  <a href="https://begreifbar.ch/" class="logo-hub" aria-label="begreifbar.ch" title="begreifbar.ch"><img src="${prefix}zeichen/begreifbar.svg" alt="" width="30" height="30"></a>
  <a href="${indexHref}" class="logo">
    Mathematik
  </a>
  <nav class="site-nav">
    <div class="dropdown">
      <button class="nav-btn${cfg.bereich==='grundlagen' ? ' aktiv':''}" onclick="toggleDD('dd-gl')">
        Grundlagenfach ▾
      </button>
      <div class="dd-menu dd-menu-gross" id="dd-gl">
        ${renderDropdown('grundlagen','dd-gl')}
      </div>
    </div>
    <div class="dropdown">
      <button class="nav-btn${cfg.bereich==='schwerpunkt' ? ' aktiv':''}" onclick="toggleDD('dd-sp')">
        Schwerpunktfach ▾
      </button>
      <div class="dd-menu dd-menu-gross" id="dd-sp">
        ${renderDropdown('schwerpunkt','dd-sp')}
      </div>
    </div>
    <div class="dropdown">
      <button class="nav-btn${(cfg.id==='glossar'||cfg.id==='kompetenzen'||cfg.id==='formeln'||cfg.id==='clips'||cfg.id==='simulationen'||cfg.id==='werkzeuge'||cfg.id==='praesentationen') ? ' aktiv':''}" onclick="toggleDD('dd-ref')">
        Nachschlagen ▾
      </button>
      <div class="dd-menu" id="dd-ref">
        <div class="dd-gruppe">
          <div class="dd-gruppe-titel">In diesem Lehrmittel</div>
          <a href="${prefix}glossar.html" class="${cfg.id==='glossar'?'dd-aktiv':''}">
            <span class="dd-nr">A–Z</span><span class="dd-tit">Glossar</span>
          </a>
          <a href="${prefix}kompetenzen.html" class="${cfg.id==='kompetenzen'?'dd-aktiv':''}">
            <span class="dd-nr">KM</span><span class="dd-tit">Kompetenzmatrix</span>
          </a>
          <a href="${prefix}formelsammlung.html" class="${cfg.id==='formeln'?'dd-aktiv':''}">
            <span class="dd-nr">∑</span><span class="dd-tit">Formelsammlung</span>
          </a>
          <a href="${prefix}praesentationen.html" class="${cfg.id==='praesentationen'?'dd-aktiv':''}">
            <span class="dd-nr">PRÄ</span><span class="dd-tit">Präsentationen</span>
          </a>
          <a href="${prefix}leitprogramme.html" class="${cfg.id==='leitprogramme'?'dd-aktiv':''}">
            <span class="dd-nr">▤</span><span class="dd-tit">Leitprogramme</span>
          </a>
          <a href="${prefix}clips.html" class="${cfg.id==='clips'?'dd-aktiv':''}">
            <span class="dd-nr">▶</span><span class="dd-tit">Clips</span>
          </a>
          <a href="${prefix}lernpfade.html" class="${cfg.id==='lernpfade'?'dd-aktiv':''}">
            <span class="dd-nr">ÜB</span><span class="dd-tit">Lernpfade</span>
          </a>
          <a href="${prefix}werkzeuge.html" class="${cfg.id==='werkzeuge'?'dd-aktiv':''}">
            <span class="dd-nr">WZ</span><span class="dd-tit">Werkzeuge</span>
          </a>
          <a href="${prefix}simulationen.html" class="${cfg.id==='simulationen'?'dd-aktiv':''}">
            <span class="dd-nr">SIM</span><span class="dd-tit">Simulationen</span>
          </a>
        </div>
        <div class="dd-gruppe">
          <div class="dd-gruppe-titel">Extern</div>
          <a href="https://www.sbfi.admin.ch/dam/de/sd-web/xCh9wCCwVgrh/formulaire_final_d.pdf" target="_blank" rel="noopener">
            <span class="dd-nr">PDF</span><span class="dd-tit">SBFI-Formelsammlung</span>
          </a>
        </div>
      </div>
    </div>
    <a href="https://physik.begreifbar.ch/" target="_blank" rel="noopener">Physik ↗</a>

    <span class="nav-sep" aria-hidden="true"></span>

    <div class="dropdown">
      <button class="nav-btn nav-meta" onclick="toggleDD('dd-ueber')">
        Über ▾
      </button>
      <div class="dd-menu dd-menu-ueber" id="dd-ueber">
        <div class="ueber-tabs" role="tablist">
          <button class="ueber-tab aktiv" role="tab" data-target="ueber-anleitung">Anleitung</button>
          <button class="ueber-tab"        role="tab" data-target="ueber-autor">Autor</button>
          <button class="ueber-tab"        role="tab" data-target="ueber-ausblick">Ausblick</button>
          <button class="ueber-tab"        role="tab" data-target="ueber-lizenz">Lizenz</button>
        </div>
        <div class="ueber-panels">
          <div class="ueber-panel aktiv" id="ueber-anleitung" role="tabpanel">${metaAnleitungHTML}</div>
          <div class="ueber-panel"        id="ueber-autor"   role="tabpanel">${metaAutorHTML}</div>
          <div class="ueber-panel"        id="ueber-ausblick" role="tabpanel">${metaAusblickHTML}</div>
          <div class="ueber-panel"        id="ueber-lizenz"   role="tabpanel">${metaLizenzHTML}</div>
        </div>
      </div>
    </div>
    <a href="${prefix}feedback.html" class="nav-btn nav-meta${cfg.id==='feedback' ? ' aktiv':''}">Kontakt &amp; Feedback</a>
  </nav>
  <div class="suche" id="suche">
    <button class="such-lupe" id="such-lupe" aria-label="Suche öffnen">🔍</button>
    <input type="search" class="such-feld" id="such-feld" autocomplete="off" spellcheck="false"
           placeholder="Suchen …  /" aria-label="Lehrmittel durchsuchen">
    <div class="such-panel" id="such-panel" role="listbox"></div>
  </div>
  <button class="burger" onclick="toggleMobileNav()" aria-label="Navigation">☰</button>
</header>
<div class="mobile-nav" id="mobile-nav">
  <a href="${indexHref}" class="mn-direkt">← Übersicht</a>
  <details class="mn-sektion"${glOffen ? ' open' : ''}>
    <summary>Grundlagenfach</summary>
    <div class="mn-sektion-body">${renderMobileGroup('grundlagen')}</div>
  </details>
  <details class="mn-sektion"${spOffen ? ' open' : ''}>
    <summary>Schwerpunktfach</summary>
    <div class="mn-sektion-body">${renderMobileGroup('schwerpunkt')}</div>
  </details>
  <details class="mn-sektion"${refAktiv ? ' open' : ''}>
    <summary>Nachschlagen</summary>
    <div class="mn-sektion-body">
      <a href="${prefix}glossar.html" class="${cfg.id==='glossar'?'mn-aktiv':''}">A–Z · Glossar</a>
      <a href="${prefix}kompetenzen.html" class="${cfg.id==='kompetenzen'?'mn-aktiv':''}">KM · Kompetenzmatrix</a>
      <a href="${prefix}formelsammlung.html" class="${cfg.id==='formeln'?'mn-aktiv':''}">∑ · Formelsammlung</a>
      <a href="${prefix}praesentationen.html" class="${cfg.id==='praesentationen'?'mn-aktiv':''}">PRÄ · Präsentationen</a>
      <a href="${prefix}leitprogramme.html" class="${cfg.id==='leitprogramme'?'mn-aktiv':''}">▤ · Leitprogramme</a>
      <a href="${prefix}clips.html" class="${cfg.id==='clips'?'mn-aktiv':''}">▶ · Clips</a>
      <a href="${prefix}lernpfade.html" class="${cfg.id==='lernpfade'?'mn-aktiv':''}">ÜB · Lernpfade</a>
      <a href="${prefix}werkzeuge.html" class="${cfg.id==='werkzeuge'?'mn-aktiv':''}">WZ · Werkzeuge</a>
      <a href="${prefix}simulationen.html" class="${cfg.id==='simulationen'?'mn-aktiv':''}">SIM · Simulationen</a>
      <a href="https://www.sbfi.admin.ch/dam/de/sd-web/xCh9wCCwVgrh/formulaire_final_d.pdf" target="_blank" rel="noopener">PDF · SBFI-Formelsammlung</a>
    </div>
  </details>
  <a href="https://physik.begreifbar.ch/" target="_blank" rel="noopener" class="mn-direkt">Physik ↗</a>
  <details class="mn-sektion">
    <summary>Über dieses Lehrmittel</summary>
    <div class="mn-sektion-body">
      <details class="mn-meta"><summary>Anleitung</summary><div class="mn-meta-body">${metaAnleitungHTML}</div></details>
      <details class="mn-meta"><summary>Autor</summary><div class="mn-meta-body">${metaAutorHTML}</div></details>
      <details class="mn-meta"><summary>Ausblick</summary><div class="mn-meta-body">${metaAusblickHTML}</div></details>
      <details class="mn-meta"><summary>Lizenz</summary><div class="mn-meta-body">${metaLizenzHTML}</div></details>
    </div>
  </details>
  <a href="${prefix}feedback.html" class="mn-direkt">Kontakt &amp; Feedback</a>
</div>`;

  // ── INJECT ───────────────────────────────────────────────────
  document.getElementById('nav-root').innerHTML = headerHTML;

  // Close dropdowns on outside click
  document.addEventListener('click', e => {
    if (!e.target.closest('.dropdown') && !e.target.closest('.nav-btn')) {
      document.querySelectorAll('.dd-menu').forEach(m => m.classList.remove('open'));
    }
  });
}

function toggleDD(id) {
  const el = document.getElementById(id);
  const wasOpen = el.classList.contains('open');
  document.querySelectorAll('.dd-menu').forEach(m => m.classList.remove('open'));
  if (!wasOpen) el.classList.add('open');
}

// Tabs innerhalb des "Über"-Dropdowns (Anleitung / Autor / Ausblick / Lizenz)
document.addEventListener('click', e => {
  const tab = e.target.closest('.ueber-tab');
  if (!tab) return;
  const wrap = tab.closest('.dd-menu-ueber');
  if (!wrap) return;
  wrap.querySelectorAll('.ueber-tab').forEach(t => t.classList.remove('aktiv'));
  wrap.querySelectorAll('.ueber-panel').forEach(p => p.classList.remove('aktiv'));
  tab.classList.add('aktiv');
  const target = wrap.querySelector('#' + tab.dataset.target);
  if (target) target.classList.add('aktiv');
});

function toggleMobileNav() {
  document.getElementById('mobile-nav').classList.toggle('open');
}

// ── Sticky ToC ────────────────────────────────────────────────
// Kurz-Labels für die wiederkehrenden Standard-Slots. Bei nicht
// gelisteten IDs bleibt der originale h2/h3-Text der Seite stehen.
const TOC_KURZ = {
  einstieg:       'Einstieg',
  definition:     'Definition',
  darstellungen:  'Darstellungen',
  typen:          'Typen',
  theorie:        'Theorie',
  aufgaben:       'Aufgaben',
  zusammenfassung:'Zusammenfassung',
  downloads:      'Zusatzmaterial',
  ressourcen:     'Externe V&AS',
  // rechtliches.html
  'datenschutz-aufruf':   'DS Seitenaufruf',
  'datenschutz-feedback': 'DS Feedback',
  // formelsammlung.html — sonst schneidet das ToC „Lerngebiet 1 · Arith…" ab
  lg1:            '1 Arithmetik/Algebra',
  lg2:            '2 Gleichungen',
  lg3:            '3 Funktionen',
  lg4:            '4 Datenanalyse',
  lg5:            '5 Geometrie'
};

// Aktive Überschrift rein aus den Positionen bestimmen: die letzte, die oberhalb
// des oberen Fensterdrittels steht. Robust auch bei Sprungmarken und schnellem
// Scrollen, wo ein IntersectionObserver keine Meldung liefert.
function markiereTocAktiv() {
  const toc = document.getElementById('toc');
  if (!toc) return;
  const headings = [...document.querySelectorAll('.content h2[id]')];
  if (!headings.length) return;
  const grenze = window.innerHeight * 0.3;
  let aktiv = headings[0];
  headings.forEach(h => { if (h.getBoundingClientRect().top <= grenze) aktiv = h; });
  toc.querySelectorAll('.toc-link').forEach(l => l.classList.remove('toc-aktiv'));
  toc.querySelector(`[href="#${aktiv.id}"]`)?.classList.add('toc-aktiv');
}
let tocFrame = 0;
function tocScrollHorcher() {
  if (tocFrame) return;                       // höchstens einmal je Bild
  tocFrame = requestAnimationFrame(() => { tocFrame = 0; markiereTocAktiv(); });
}
function tocHashHorcher() { markiereTocAktiv(); }

function buildToC() {
  const toc = document.getElementById('toc');
  if (!toc) return;
  const headings = document.querySelectorAll('.content h2[id]');
  if (headings.length < 2) { toc.closest('.toc-wrap')?.remove(); return; }

  // Aus buildNav-Aufruf: Kapitelnummer + Prev/Next
  const cfg = window.__navCfg || {};
  const kapitel = cfg.kapitelNr
    ? `Kapitel <span class="toc-kapnr">${cfg.kapitelNr}</span>`
    : 'Auf dieser Seite';
  const prevLink = cfg.prev
    ? `<a href="${cfg.prev.url}" class="toc-prev" title="${cfg.prev.titel}">← ${cfg.prev.nr}</a>`
    : '';
  const nextLink = cfg.next
    ? `<a href="${cfg.next.url}" class="toc-next" title="${cfg.next.titel}">${cfg.next.nr} →</a>`
    : '';

  toc.innerHTML =
    (prevLink ? `<div class="toc-nav toc-nav-oben">${prevLink}</div>` : '') +
    `<button type="button" class="toc-title" title="Zum Seitenanfang">${kapitel}<span class="toc-title-pfeil" aria-hidden="true">↑</span></button>` +
    [...headings].map(h => {
      const label = TOC_KURZ[h.id] || h.textContent;
      return `
      <a href="#${h.id}" class="toc-link toc-${h.tagName.toLowerCase()}" title="${h.textContent.trim()}">
        ${label}
      </a>`;
    }).join('') +
    (nextLink ? `<div class="toc-nav toc-nav-unten">${nextLink}</div>` : '');

  // Markierung sofort setzen und beim Scrollen nachführen. Früher lief das über
  // einen IntersectionObserver mit dem Band 20–30 % der Fensterhöhe: der meldet
  // nur, wenn eine Überschrift dieses Band durchquert — beim Laden, nach einem
  // Ansichtswechsel und nach Sprungmarken blieb darum gar nichts markiert.
  markiereTocAktiv();
  window.removeEventListener('scroll', tocScrollHorcher);
  window.addEventListener('scroll', tocScrollHorcher, { passive: true });
  window.removeEventListener('hashchange', tocHashHorcher);
  window.addEventListener('hashchange', tocHashHorcher);

  // Sofortige, konsistente Markierung beim Klick;
  // Sprünge sind instant (kein Smooth-Scroll), wie bei der Titelwahl.
  toc.querySelectorAll('.toc-link').forEach(link => {
    link.addEventListener('click', () => {
      document.querySelectorAll('.toc-link').forEach(l => l.classList.remove('toc-aktiv'));
      link.classList.add('toc-aktiv');
    });
  });
  // Kapiteltitel = Sprung an den Seitenanfang (instant), Markierung zurücksetzen.
  const titelEl = toc.querySelector('.toc-title');
  if (titelEl) titelEl.addEventListener('click', () => {
    window.scrollTo(0, 0);
    history.replaceState(null, '', location.pathname + location.search);
    document.querySelectorAll('.toc-link').forEach(l => l.classList.remove('toc-aktiv'));
  });
}

document.addEventListener('DOMContentLoaded', buildToC);
