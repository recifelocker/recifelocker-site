/**
 * Pautas automáticas – AirLocker Recife e Magnus
 * Toda segunda-feira puxa do Google Search Console as buscas que fizeram cada site
 * aparecer no Google (últimos 28 dias) e grava nesta planilha.
 * Os robôs dos blogs leem esta planilha para escolher os temas dos artigos.
 */

const SITES = [
  { site: 'sc-domain:recifelocker.com.br', base: 'https://recifelocker.com.br',
    buscas: 'Buscas – últimos 28 dias', hist: 'Histórico' },
  { site: 'https://www.magnustelecom.com.br/', base: 'https://www.magnustelecom.com.br',
    buscas: 'Magnus – Buscas (28 dias)', hist: 'Magnus – Histórico' }
];

const fmt = d => Utilities.formatDate(d, 'America/Recife', 'yyyy-MM-dd');

function atualizarPautas() {
  const erros = [];
  SITES.forEach(s => { try { puxar(s); } catch (e) { erros.push(s.site + ': ' + e.message); } });
  if (erros.length) throw new Error(erros.join('\n'));
}

function puxar(cfg) {
  const fim = new Date(Date.now() - 3 * 864e5);          // o Search Console tem ~3 dias de atraso
  const ini = new Date(fim.getTime() - 27 * 864e5);
  const url = 'https://www.googleapis.com/webmasters/v3/sites/' + encodeURIComponent(cfg.site) + '/searchAnalytics/query';
  const resp = UrlFetchApp.fetch(url, {
    method: 'post',
    contentType: 'application/json',
    headers: { Authorization: 'Bearer ' + ScriptApp.getOAuthToken() },
    payload: JSON.stringify({ startDate: fmt(ini), endDate: fmt(fim), dimensions: ['query', 'page'], rowLimit: 1000 }),
    muteHttpExceptions: true
  });
  if (resp.getResponseCode() !== 200) throw new Error('Search Console respondeu: ' + resp.getContentText());

  const linhas = (JSON.parse(resp.getContentText()).rows || [])
    .map(r => [r.keys[0], r.impressions, r.clicks, Math.round(r.ctr * 1000) / 10, Math.round(r.position * 10) / 10,
               r.keys[1].replace(cfg.base, '') || '/'])
    .sort((a, b) => b[1] - a[1]);

  const ss = SpreadsheetApp.getActive();
  const sh = ss.getSheetByName(cfg.buscas) || ss.insertSheet(cfg.buscas);
  sh.clear();
  sh.getRange(1, 1, 1, 6).setValues([['Busca', 'Impressões', 'Cliques', 'CTR (%)', 'Posição média', 'Página']])
    .setFontWeight('bold').setBackground('#462AC8').setFontColor('#FFFFFF');
  sh.setFrozenRows(1);
  if (linhas.length) sh.getRange(2, 1, linhas.length, 6).setValues(linhas);
  sh.getRange(linhas.length + 3, 1).setValue('Atualizado em ' + fmt(new Date()) + ' · período ' + fmt(ini) + ' a ' + fmt(fim));
  [320, 100, 80, 80, 110, 320].forEach((w, i) => sh.setColumnWidth(i + 1, w));

  let hist = ss.getSheetByName(cfg.hist);
  if (!hist) {
    hist = ss.insertSheet(cfg.hist);
    hist.appendRow(['Semana', 'Busca', 'Impressões', 'Cliques', 'Posição média']);
    hist.getRange(1, 1, 1, 5).setFontWeight('bold');
    hist.setFrozenRows(1);
  }
  const top = linhas.slice(0, 100).map(l => [fmt(new Date()), l[0], l[1], l[2], l[4]]);
  if (top.length) hist.getRange(hist.getLastRow() + 1, 1, top.length, 5).setValues(top);
}

/** Rode uma vez: agenda a atualização para toda segunda-feira, às 6h. */
function instalarAgendamento() {
  ScriptApp.getProjectTriggers().forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('atualizarPautas').timeBased().onWeekDay(ScriptApp.WeekDay.MONDAY).atHour(6).create();
  atualizarPautas();
}
