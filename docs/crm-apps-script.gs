/**
 * CRM de leads – AirLocker Recife
 * Recebe os pedidos de orçamento do site recifelocker.com.br, grava na planilha
 * "CRM Leads – AirLocker Recife" e avisa por e-mail.
 *
 * Como instalar (uma vez):
 * 1. Abra a planilha > Extensões > Apps Script. Apague o que estiver lá e cole este código. Salve.
 * 2. No menu de funções, escolha "configurar" e clique em Executar (autorize com sua conta Google).
 * 3. Clique em Implantar > Nova implantação > tipo "App da Web".
 *    Executar como: Eu  |  Quem pode acessar: Qualquer pessoa  >  Implantar.
 * 4. Copie o endereço do "App da Web" (termina em /exec) e envie para o Claude.
 */

const EMAIL_AVISO = 'gabriel@magnustelecom.com.br';
const COLUNAS = ['Data/hora', 'Nome', 'WhatsApp', 'Condomínio/Empresa', 'Cidade', 'Nº de unidades',
                 'Perfil', 'Página de origem', 'Status'];
const STATUS = ['Novo', 'Em contato', 'Visita agendada', 'Proposta enviada', 'Fechado', 'Perdido'];

function doPost(e) {
  const p = (e && e.parameter) || {};
  if (p.site) return resposta({ ok: true });            // campo-isca contra robôs de spam
  if (!p.nome || !p.whatsapp) return resposta({ ok: false });

  const limpa = v => {                                   // evita fórmulas injetadas na planilha
    v = String(v || '').slice(0, 300).trim();
    return /^[=+\-@]/.test(v) ? "'" + v : v;
  };
  const linha = [new Date(), limpa(p.nome), limpa(p.whatsapp), limpa(p.condominio), limpa(p.cidade),
                 limpa(p.unidades), limpa(p.perfil), limpa(p.pagina), 'Novo'];

  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try { planilha().appendRow(linha); } finally { lock.releaseLock(); }

  const fone = String(p.whatsapp || '').replace(/\D/g, '');
  const linkWhats = 'https://wa.me/' + (fone.length <= 11 ? '55' + fone : fone);
  MailApp.sendEmail({
    to: EMAIL_AVISO,
    subject: 'Novo lead AirLocker Recife: ' + (p.condominio || p.nome),
    htmlBody:
      '<h2>Novo pedido de orçamento pelo site</h2>' +
      '<p><b>Nome:</b> ' + esc(p.nome) + '<br><b>WhatsApp:</b> <a href="' + linkWhats + '">' + esc(p.whatsapp) + '</a>' +
      '<br><b>Condomínio/empresa:</b> ' + esc(p.condominio) + '<br><b>Cidade:</b> ' + esc(p.cidade) +
      '<br><b>Unidades:</b> ' + esc(p.unidades) + '<br><b>Perfil:</b> ' + esc(p.perfil) +
      '<br><b>Página:</b> ' + esc(p.pagina) + '</p>' +
      '<p><a href="' + SpreadsheetApp.getActive().getUrl() + '">Abrir o CRM de leads</a></p>'
  });
  return resposta({ ok: true });
}

function doGet() { return resposta({ ok: true, servico: 'CRM AirLocker Recife' }); }

function configurar() {
  const sh = planilha();
  sh.setName('Leads');
  if (sh.getMaxColumns() > COLUNAS.length)               // remove colunas que não são mais usadas
    sh.deleteColumns(COLUNAS.length + 1, sh.getMaxColumns() - COLUNAS.length);
  sh.getRange(1, 1, 1, COLUNAS.length).setValues([COLUNAS]);
  sh.setFrozenRows(1);
  sh.getRange(1, 1, 1, COLUNAS.length).setFontWeight('bold').setBackground('#462AC8').setFontColor('#FFFFFF');
  sh.getRange('A:A').setNumberFormat('dd/MM/yyyy HH:mm');
  const regra = SpreadsheetApp.newDataValidation().requireValueInList(STATUS, true).build();
  sh.getRange('I2:I1000').setDataValidation(regra);
  const cores = { 'Novo': '#E8E2FF', 'Em contato': '#FFF4C2', 'Visita agendada': '#D6F5F2',
                  'Proposta enviada': '#FFE0F0', 'Fechado': '#D9F7D9', 'Perdido': '#EEEEEE' };
  const regras = Object.keys(cores).map(s => SpreadsheetApp.newConditionalFormatRule()
      .whenTextEqualTo(s).setBackground(cores[s]).setRanges([sh.getRange('I2:I1000')]).build());
  sh.setConditionalFormatRules(regras);
  [140, 160, 130, 200, 150, 110, 130, 220, 140].forEach((w, i) => sh.setColumnWidth(i + 1, w));
}

function planilha() { return SpreadsheetApp.getActive().getSheets()[0]; }
function esc(v) { return String(v || '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])); }
function resposta(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
