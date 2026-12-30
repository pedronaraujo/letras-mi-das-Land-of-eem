/* Personagens prontos: as fichas vêm sem o texto das regras, que é completado com os compêndios do eem-patreon instalados na mesa. */
const ID = 'letras-miudas-eem'

/** Troca cada item resumido pelo item inteiro do compêndio, com efeitos e automação. Devolve os itens que não foram achados. */
export async function completarFichas(atores) {
  const faltam = []
  for (const ator of atores) {
    const resumidos = ator.items.filter((i) => i.flags?.[ID]?.fonte)
    const novos = []
    for (const item of resumidos) {
      const { fonte, nota, patreon } = item.flags[ID]
      const doc = await fromUuid(fonte).catch(() => null)
      if (!doc) { faltam.push(`${ator.name}: ${item.name}`); continue }
      const o = doc.toObject()
      o._id = item.id
      o.sort = item.sort
      o.system.description += nota ?? ''
      o.system.collapsed = true
      o.flags = foundry.utils.mergeObject(o.flags ?? {}, { 'eem-patreon': patreon ?? {} })
      o._stats = { ...(o._stats ?? {}), compendiumSource: fonte }
      novos.push(o)
    }
    if (!novos.length) continue
    await ator.deleteEmbeddedDocuments('Item', novos.map((o) => o._id))
    await ator.createEmbeddedDocuments('Item', novos, { keepId: true })
    const { courage, qp } = ator.system
    await ator.update({ 'system.courage.value': courage.max, 'system.qp.value': qp.max })
  }
  return faltam
}
