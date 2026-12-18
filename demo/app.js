/* voo-direito-api — demo local: o mesmo núcleo de regras da API,
   rodando no navegador. Sem HTML injetado: tudo via textContent. */
"use strict";

var NORMAS = {
  info: { nome: "Resolução ANAC nº 819/2026", vigencia: "25/11/2026" },
  assist: { nome: "Resolução ANAC nº 813/2026", vigencia: "26/10/2026" },
  geral: { nome: "Resolução ANAC nº 400/2016", vigencia: "14/03/2017" },
  pnae: { nome: "Resolução ANAC nº 280/2013", vigencia: "12/12/2013" }
};

function direitos(espera, pernoite, pcd, situacao, negada, bagagem) {
  var lista = [];
  lista.push({
    titulo: "Informação clara sobre o voo e os seus direitos", exigivel: true,
    texto: "A companhia tem que informar o motivo e a previsão do atraso ou " +
      "cancelamento e quais são os seus direitos. Peça a declaração de " +
      "contingência por escrito.", norma: NORMAS.info, prazo: null
  });
  lista.push({
    titulo: "Comunicação gratuita após 1h — NÃO existe mais", exigivel: false,
    texto: "Na regra antiga, após 1h de espera havia comunicação gratuita. " +
      "Desde 26/10/2026 esse item saiu da assistência: o que vale agora é " +
      "alimentação a partir de 2h e hospedagem a partir de 4h com pernoite.",
    norma: NORMAS.assist, prazo: null
  });
  var alimentacao = espera >= 2;
  lista.push({
    titulo: "Alimentação a partir de 2h de espera", exigivel: alimentacao,
    texto: alimentacao
      ? "Com 2h ou mais de espera, a companhia deve oferecer alimentação " +
        "(refeição ou voucher equivalente). Peça no balcão e guarde o comprovante."
      : "Faltam " + (2 - espera).toFixed(1).replace(".", ",") + "h para a faixa " +
        "da alimentação (2h de espera), se a espera continuar.",
    norma: NORMAS.assist, prazo: "a partir de 2h de espera"
  });
  var hospedagem = espera >= 4 && pernoite;
  var textoHosp;
  if (hospedagem) {
    textoHosp = "Com 4h ou mais de espera e pernoite, a companhia deve oferecer " +
      "hospedagem e o traslado de ida e volta entre aeroporto e hotel.";
  } else if (espera >= 4) {
    textoHosp = "A espera passou de 4h, mas hospedagem e traslado só são devidos " +
      "quando a espera exige pernoite. Se o novo voo só sai amanhã, marque o pernoite.";
  } else {
    textoHosp = "Faltam " + (4 - espera).toFixed(1).replace(".", ",") + "h para a " +
      "faixa de hospedagem (4h de espera com pernoite), se a espera continuar.";
  }
  lista.push({
    titulo: "Hospedagem e traslado a partir de 4h com pernoite", exigivel: hospedagem,
    texto: textoHosp, norma: NORMAS.assist,
    prazo: "a partir de 4h de espera, havendo pernoite"
  });
  if (negada) {
    lista.push({
      titulo: "Reembolso das despesas comprovadas em até 7 dias", exigivel: true,
      texto: "Se a companhia não conseguiu prestar a assistência devida, você pode " +
        "gastar por conta própria e pedir o reembolso das despesas comprovadas: " +
        "guarde notas e recibos e protocole o pedido; o pagamento deve sair em até 7 dias.",
      norma: NORMAS.assist, prazo: "pagamento em até 7 dias do pedido com comprovantes"
    });
  }
  if (situacao !== "atraso" || espera >= 4) {
    lista.push({
      titulo: "Reacomodação ou reembolso do bilhete — a escolha é sua", exigivel: true,
      texto: "Em cancelamento, embarque negado ou atraso longo, você escolhe: ser " +
        "reacomodado no próximo voo disponível ou receber o reembolso do trecho " +
        "não voado. A companhia não pode impor a opção mais barata para ela.",
      norma: NORMAS.geral, prazo: null
    });
  }
  if (pcd) {
    lista.push({
      titulo: "Assistência prioritária (passageiro com deficiência)", exigivel: true,
      texto: "Passageiro com necessidade de assistência especial tem prioridade na " +
        "assistência, na reacomodação e no embarque, incluindo o acompanhante " +
        "quando aplicável. Peça o registro do atendimento prioritário.",
      norma: NORMAS.pnae, prazo: null
    });
  }
  if (bagagem !== "nenhuma") {
    var rotulo = { extraviada: "bagagem extraviada", danificada: "bagagem danificada",
      atrasada: "bagagem atrasada" }[bagagem];
    lista.push({
      titulo: "Registro imediato: " + rotulo, exigivel: true,
      texto: "Registre a ocorrência ainda no aeroporto, no balcão da companhia, e " +
        "guarde o comprovante do registro (RIB) e a etiqueta da bagagem. Sem esse " +
        "registro na hora, provar o problema depois fica muito mais difícil.",
      norma: NORMAS.geral, prazo: "registrar imediatamente, ainda no aeroporto"
    });
  }
  return lista;
}

function el(tag, classe, texto) {
  var node = document.createElement(tag);
  if (classe) { node.className = classe; }
  if (texto) { node.textContent = texto; }
  return node;
}

function renderizar() {
  var espera = parseFloat(document.getElementById("espera").value);
  var pernoite = document.getElementById("pernoite").checked;
  var pcd = document.getElementById("pcd").checked;
  var negada = document.getElementById("negada").checked;
  var situacao = document.getElementById("situacao").value;
  var bagagem = document.getElementById("bagagem").value;
  var erro = document.getElementById("erro");
  if (!isFinite(espera) || espera < 0 || espera > 12) {
    erro.textContent = "Informe uma espera entre 0 e 12 horas.";
    return;
  }
  erro.textContent = "";
  document.getElementById("espera-saida").textContent =
    String(espera).replace(".", ",") + "h";
  var lista = direitos(espera, pernoite, pcd, situacao, negada, bagagem);
  var quadro = document.getElementById("quadro");
  quadro.textContent = "";
  quadro.setAttribute("aria-busy", "false");
  var exigiveis = [];
  lista.forEach(function (d) {
    var cartao = el("article", "cartao" + (d.exigivel ? " exigivel" : ""));
    cartao.appendChild(el("span", "selo", d.exigivel ? "EXIGÍVEL AGORA" : "AINDA NÃO"));
    cartao.appendChild(el("h3", null, d.titulo));
    cartao.appendChild(el("p", null, d.texto));
    if (d.prazo) { cartao.appendChild(el("p", "prazo", "Prazo: " + d.prazo)); }
    cartao.appendChild(el("p", "fonte",
      d.norma.nome + " · vigente desde " + d.norma.vigencia + " · fonte: ANAC (anac.gov.br)"));
    quadro.appendChild(cartao);
    if (d.exigivel) { exigiveis.push(d.titulo); }
  });
  document.getElementById("vazio").hidden = exigiveis.length > 1;
  document.getElementById("resumo").textContent = exigiveis.length
    ? "Com " + String(espera).replace(".", ",") + "h de espera, você já pode exigir: " +
      exigiveis.join("; ") + "."
    : "Nenhuma faixa de assistência atingida ainda.";
  var consulta = "GET /assistencia?espera_horas=" + espera +
    "&pernoite=" + (pernoite ? "sim" : "nao") + "&pcd=" + (pcd ? "sim" : "nao") +
    "&situacao=" + situacao;
  if (negada) { consulta += "&assistencia_negada=sim"; }
  if (bagagem !== "nenhuma") { consulta += "&bagagem=" + bagagem; }
  document.getElementById("consulta").textContent = consulta;
}

var EXEMPLOS = {
  curta: { espera: 1.5, pernoite: false, pcd: false, negada: false, situacao: "atraso", bagagem: "nenhuma" },
  almoco: { espera: 3, pernoite: false, pcd: false, negada: false, situacao: "atraso", bagagem: "nenhuma" },
  pernoite: { espera: 6, pernoite: true, pcd: false, negada: true, situacao: "atraso", bagagem: "nenhuma" },
  cancelado: { espera: 5, pernoite: true, pcd: true, negada: false, situacao: "cancelamento", bagagem: "extraviada" }
};

document.addEventListener("DOMContentLoaded", function () {
  document.getElementById("formulario").addEventListener("submit", function (ev) {
    ev.preventDefault();
    renderizar();
  });
  ["espera", "pernoite", "pcd", "negada", "situacao", "bagagem"].forEach(function (id) {
    document.getElementById(id).addEventListener("input", renderizar);
    document.getElementById(id).addEventListener("change", renderizar);
  });
  document.querySelectorAll("[data-exemplo]").forEach(function (botao) {
    botao.addEventListener("click", function () {
      var ex = EXEMPLOS[botao.getAttribute("data-exemplo")];
      document.getElementById("espera").value = ex.espera;
      document.getElementById("pernoite").checked = ex.pernoite;
      document.getElementById("pcd").checked = ex.pcd;
      document.getElementById("negada").checked = ex.negada;
      document.getElementById("situacao").value = ex.situacao;
      document.getElementById("bagagem").value = ex.bagagem;
      renderizar();
    });
  });
  renderizar();
});
