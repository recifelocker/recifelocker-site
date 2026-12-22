/**
 * Pautas automáticas – AirLocker Recife
 * Toda segunda-feira puxa do Google Search Console as buscas que fizeram o site
 * recifelocker.com.br aparecer no Google (últimos 28 dias) e grava nesta planilha.
 * O robô do blog lê esta planilha para escolher os temas dos artigos.
 *
 * Como instalar (uma vez) – veja as instruções enviadas no chat.
 */

const SITE = 'sc-domain:recifelocker.com.br';

function atualizarPautas() {
  const fim = new Date(Date.now() - 3 * 864e5);          // o Search Console tem ~3 dias de atraso
  const ini = new Date(fim.getTime() - 27 * 864e5);
  const fmt = d => Utilities.formatDate(d, 'America/Recife', 'yyyy-MM-dd');

  const url = 'https://www.googleapis.com/webmasters/v3/sites/' + encodeURIComponent(SITE) + '/searchAnalytics/query';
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
               r.keys[1].replace('https://recifelocker.com.br', '') || '/'])
    .sort((a, b) => b[1] - a[1]);

  const ss = SpreadsheetApp.getActive();
  const sh = ss.getSheets()[0];
  sh.setName('Buscas – últimos 28 dias');
  sh.clear();
  sh.getRange(1, 1, 1, 6).setValues([['Busca', 'Impressões', 'Cliques', 'CTR (%)', 'Posição média', 'Página']])
    .setFontWeight('bold').setBackground('#462AC8').setFontColor('#FFFFFF');
  sh.setFrozenRows(1);
  if (linhas.length) sh.getRange(2, 1, linhas.length, 6).setValues(linhas);
  sh.getRange(linhas.length + 3, 1).setValue('Atualizado em ' + fmt(new Date()) + ' · período ' + fmt(ini) + ' a ' + fmt(fim));
  [320, 100, 80, 80, 110, 320].forEach((w, i) => sh.setColumnWidth(i + 1, w));

  let hist = ss.getSheetByName('Histórico');
  if (!hist) {
    hist = ss.insertSheet('Histórico');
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
