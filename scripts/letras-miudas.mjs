/* Letras Miúdas: revelar salas do Leviatã e controlar o Fôlego. */
import { completarFichas } from './fichas.mjs'

const ID = 'letras-miudas-eem'
const SALAS = {
  2: 'O esôfago', 3: 'A despensa', 4: 'O lago gástrico', 5: 'Vila Bucho', 6: 'As costelas', 7: 'Os cristais do canto',
  8: 'O nó dos nervos', 9: 'A porta da caveira', 10: 'As gaiolas', 11: 'A geleia', 12: 'O cofre', 13: 'A sala do trono', 14: 'A saída',
}
const SINAIS = {
  6: 'A barriga sobe e desce devagar, como um navio calmo.',
  5: 'A barriga sobe e desce devagar, como um navio calmo.',
  4: 'Um gemido longo. Os lampiões balançam.',
  3: 'As paredes esfriam. O chão inclina para a frente.',
  2: 'Água entra pela boca. Andar ficou difícil: –1 em Testes de Movimento.',
  1: 'Os ouvidos estalam com a pressão.',
  0: 'Tudo começa a afundar.',
}
const { DialogV2 } = foundry.applications.api
const sala = (tile) => tile.getFlag(ID, 'sala')
const cenaDoMapa = () => {
  const temNevoa = (c) => c?.tiles.some(sala)
  return temNevoa(canvas.scene) ? canvas.scene : game.scenes.find(temNevoa)
}

async function salas() {
  if (!game.user.isGM) return
  const cena = cenaDoMapa()
  if (!cena) return ui.notifications.warn('Importe primeiro a aventura Letras Miúdas')
  const nevoas = cena.tiles.filter(sala).sort((a, b) => sala(a) - sala(b))
  const linhas = nevoas.map((t) => {
    const n = sala(t)
    return `<label class="bsa-sala"><input type="checkbox" name="s${n}" ${t.hidden ? 'checked' : ''}> ${n}. ${SALAS[n]}</label>`
  }).join('')
  const dados = await DialogV2.input({
    window: { title: 'Salas reveladas aos jogadores' },
    content: `<p>Marque as salas que os jogadores já podem ver.</p><div class="bsa-salas">${linhas}</div>`,
    ok: { label: 'Aplicar' },
    rejectClose: false,
  })
  if (!dados) return
  const mudancas = nevoas.map((t) => ({ _id: t.id, hidden: !!dados[`s${sala(t)}`] })).filter((u) => cena.tiles.get(u._id).hidden !== u.hidden)
  if (mudancas.length) await cena.updateEmbeddedDocuments('Tile', mudancas)
}

async function mudarFolego(valor) {
  const novo = Math.clamp(valor, 0, 6)
  await game.settings.set(ID, 'folego', novo)
  const pontos = Array.from({ length: 6 }, (_, i) => `<span class="${i < novo ? 'cheio' : ''}"></span>`).join('')
  await ChatMessage.create({ speaker: { alias: 'O chão respira' }, content: `<div class="bsa-folego"><div class="pontos" aria-label="${novo} de 6">${pontos}</div><p>${SINAIS[novo]}</p></div>` })
}

async function folego() {
  if (!game.user.isGM) return
  const atual = game.settings.get(ID, 'folego')
  const acao = await DialogV2.wait({
    window: { title: 'Fôlego do Leviatã' },
    content: `<p>Fôlego atual: <strong>${atual}</strong> de 6.</p><p>Cada botão mostra no chat o que o grupo percebe.</p>`,
    buttons: [
      { action: 'menos', label: 'Perde 1', icon: 'fas fa-minus', default: true },
      { action: 'mais', label: 'Recupera 1', icon: 'fas fa-plus' },
      { action: 'mostrar', label: 'Só mostrar', icon: 'fas fa-comment' },
      { action: 'zerar', label: 'Voltar a 6', icon: 'fas fa-rotate-left' },
    ],
    rejectClose: false,
  })
  if (acao === 'menos') await mudarFolego(atual - 1)
  else if (acao === 'mais') await mudarFolego(atual + 1)
  else if (acao === 'mostrar') await mudarFolego(atual)
  else if (acao === 'zerar') await mudarFolego(6)
}

Hooks.once('init', () => {
  game.settings.register(ID, 'folego', { scope: 'world', config: false, type: Number, default: 6 })
  game.modules.get(ID).api = { salas, folego, mudarFolego, completarFichas }
})

// O Mestre enxerga através da névoa; os jogadores não.
Hooks.on('refreshTile', (tile) => {
  if (!game.user.isGM || !tile.mesh || !tile.document.flags?.[ID]?.sala) return
  tile.mesh.alpha = tile.document.hidden ? 0.08 : 0.45
})

// O sistema 2.2.6 calcula o Brio de criaturas e bichos como NaN (lê a linha da classe em vez do número).
// Só corrige quando o valor vem inválido; se o sistema for consertado, isto não faz nada.
Hooks.once('setup', () => {
  const classe = CONFIG.Actor.documentClass
  const original = classe?.prototype?.prepareAdversaryData
  if (!original) return
  classe.prototype.prepareAdversaryData = function (...args) {
    original.apply(this, args)
    if (Number.isNaN(this.system.skills?.mettle)) this.system.skills = { mettle: Number(this._source.system.skills?.mettle) || 0 }
  }
})

// Ao importar a aventura, completa os personagens prontos com o texto das regras.
Hooks.on('importAdventure', async (aventura) => {
  if (!aventura.pack?.startsWith(`${ID}.`) || !game.user.isGM) return
  const prontos = game.actors.filter((a) => a.type === 'player' && a.items.some((i) => i.flags?.[ID]?.fonte))
  if (!prontos.length) return
  const faltam = await completarFichas(prontos)
  if (faltam.length) ui.notifications.warn('Para completar as Habilidades dos personagens prontos, ative o módulo eem-patreon e importe a aventura de novo.', { permanent: true })
})
