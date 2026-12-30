"""Os 10 personagens prontos de nível 1: um por Classe (6 do Livro Básico e 4 do Patreon), sem repetir Povo, Terra Natal nem história.
Os Benefícios e as Habilidades vêm dos dados do módulo eem-patreon (data/criacao.json e data/dev-itens.json)."""
import json,os,copy,re
PAT=os.environ.get('EEM_PATREON','/home/claude/pedronaraujo/eem-patreon')
# nome: (id no compêndio, ícone, espaços, dado de uso, tipo, custo, descrição)
RAC='<p>Alimenta 1 pessoa por uso.</p>'
MUN={'Armadilha de Urso':('5HO4W1T8MiVBIaqb','armadilha',1,'','tool','Copper'),'Saco de Dormir':('jbd5b6eODrJkTO73','tenda',1,'','tool','Copper'),'Cantil':('7TO59SLlkrOP1bWW','garrafa',1,'','tool','Copper'),'Faca':('ObEClNO3nx8Sz1mM','adaga_costas',1,'','bladed','Copper'),
'Rações Normais':('s8OFbo4rydzfWwbF','pao',1,'d6','consumable','Copper',RAC),'Guarda-chuva':('gkVcp8HzdzoGDGlC','nuvem_tempo',1,'','tool','Copper'),'Bengala':('OmOZr1Q9Qh7zzicD','cajado',2,'','tool','Copper'),'Utensílios de Cozinha':('Q00resp94JdTM1Am','panela',2,'','tool','Copper'),
'Revista em Quadrinhos [valiosa]':('B5w2Ubm0te3vfBf9','livro',0,'','trinket','Silver'),'Papel e Caneta':('SdQ5bYaiAorkfleF','pena_escrever',0,'','tool','Copper'),'Abridor de Latas':('ubojn2jAG9TFiooR','chave_inglesa',1,'','tool',''),'Muda de Roupas Finas':('ixnZK7Hn03ufIrhL','roupa',1,'','clothing',''),'Espelho':('M0Aa8hm2xwaQ9b5h','espelho',1,'','tool','Copper'),
'Repelente de Insetos':('IpzFQFSJ6yenGL9e','besouro',0,'','tool','Copper'),'Balde de Isca':('aFQN98G0sqLtAdyO','barril',1,'','tool','Copper'),'Tocha':('3qSzvsqF6EqkD7py','tocha',1,'','tool','Copper'),'Vara de Pescar':('V0z2Fzd3nukdYmmO','peixe',2,'','tool','Copper'),'Rede':('nEXt7ouShPAQoBze','rede',2,'','tool','Copper'),'Kit de Alquimia':('4Szwz9Rv1QNYFtp4','pocao',2,'','tool','Silver'),
'Bússola':('rQPbv5q9MZNg2egp','bussola',0,'','tool','Copper'),'Arpéu':('lcn2nVZNMnBvSlFN','gancho',1,'','tool','Copper'),'Velho Mapa [valioso]':('w0DwYzZrfZFW6OZA','mapa',0,'','tool','Silver'),"Odre d'Água":('SxPoIRdN08XFwT1q','odre',1,'','tool','Copper'),'Corda de 15 m':('uX2edB0ATc7PWEUq','corda',2,'','tool','Copper'),
'Isqueiro':('zlvwL6uelic39VPi','fogueira',0,'','tool','Copper'),'Lamparina':('CZY6n6CODAWhxCw2','lanterna',1,'','tool','Copper'),'Serra':('mQ00aWfrFjuzarqx','martelo',1,'','tool','Copper'),'Cartucho de Dinamite':('A2uZUHDWafdnKw8k','bomba',1,'','tool',''),'Ferramentas de Manufatura':('b11na1rUiA3GOuyZ','martelo',2,'','tool','Silver'),
'Apito':('lAwU53zq7yLwfLw1','flauta',0,'','tool','Copper'),'Ração Animal':('8CjiX26x7hwouoHi','trigo',1,'d12','consumable','Copper','<p>Só serve para montarias e mascotes. Alimenta 1 animal por uso.</p>'),'Rações Gourmet':('oCKsYizV5jFWsIJ7','pao',1,'d10','consumable','Silver','<p>Alimenta 4 pessoas por uso.</p>'),'Caneta e Diário':('qyCV2EkCIIlJjGd5','pena_escrever',1,'','tool','Copper'),
'Pé de Cabra':('iN0gm1JAU67C9c4l','chave_inglesa',1,'','tool','Copper'),'Capacete':('kp9sW1X5dooACHyV','elmo',1,'','tool','Silver'),'Cadeirinha de Rapel':('z6BJpjiIR8C1KQic','corda',1,'','tool','Copper x2'),'Picareta':('sod8BtzItWSAa6YV','picareta',2,'','tool','Copper'),
'Harpa':('E6pPoHpDvKtlG19p','harpa',3,'','tool','Gold'),'Caixinha de Música':('N9QZcNdSEfS9b3n1','nota_musical',1,'','trinket','Silver'),'Pena e Pote de Tinta':('76wMOAZHupB7iGSt','pena_escrever',0,'','tool','Copper'),'Foice':('YLuBjR4DgGqxyjG5','foice',3,'','bladed','Copper x2'),'Funda':('TnJrwZ64a3bPChAw','estilingue',1,'','ranged','Copper'),
'Lança de Justa':('VgivT1Dt5klpwsi9','lanca',3,'','polearm','Silver'),'Porretão':('bEvE5b0Dgz2bH2E0','porrete',3,'','blunt','Silver'),'Adaga de Aparar':('V9LZWAmFVjx5V3vA','adaga_costas',1,'','bladed','Silver'),'Caldeirão':('4ZlzXqArbcwrvzar','caldeirao',3,'','tool','Copper'),'Vassoura':('M7g2gWt46xepo4N2','vassoura',1,'','tool','Copper'),
'Livro-Caixa':('RsfUjx7WCCvbYTzR','livro',1,'','tool','Copper'),'Óculos e Bigode Falso':('ItF8fIbU3nyARu0r','oculos',0,'','tool','Copper'),'Rapieira':('JuXGWuNa9KQbdodb','espada',1,'','bladed','Silver'),'Estandarte':('MdzP8PF57doNHMOV','bandeira',2,'','tool','Copper'),
# itens das Terras Natais do Patreon que não têm par no compêndio do sistema
'Manto':(None,'capa',1,'','clothing','Copper'),'Óculos de Proteção':(None,'oculos',0,'','tool','Copper'),'Eletrochoque':(None,'raio',1,'','tool','Copper'),'Machadinha':(None,'machado',1,'','bladed','Copper'),'Rede de Borboleta':(None,'rede',1,'','tool','Copper'),'Lanterna':(None,'lanterna',1,'','tool','Copper'),'Repelente de Pixies':(None,'besouro',0,'','tool','Copper'),'Barraca':(None,'tenda',2,'','tool','Copper'),
'*':(None,'amuleto',0,'','trinket','')}
AT={'vim':('charm','inspire','mettle','perception'),'vigor':('athletics','intimidate','might','vitality'),'knack':('nimbleness','search','sneak','trickery'),'knowhow':('lore','realms','tinker','wilderness')}
# equip: (item do compêndio, nome na ficha, detalhe)
PJ=[
dict(k='novelo',nome='Seu Novelo Sem-Fim',pron='ele/dele',classe='bard',povo='spithra',tam='medium',terra='shrym',at=(2,-1,0,1),aj=('mettle','wilderness','trickery','athletics'),bonus='tinker',pen='realms',ben=('gossamer-thread','great-climber'),pec='appetite',esc=('string-instrument','storyteller'),prof=('Conserto','Avaliação de Sucata'),
 resumo='O contador de histórias que nunca chegou a um final',
 bio='Minha avó tecia histórias em teia, uma por noite. Morreu no meio da melhor delas. Tenho setenta e um anos, oito pernas e ainda não sei como termina.',
 aliado='Rebimboca, sucateira muçara que me vende corda de harpa a preço de amigo.',rival='Maestro Zum-Zum, um warsp que publicou três das minhas histórias com o nome dele.',
 contrato='Três navios sumiram e ninguém viu o final. História sem final me dá coceira nas oito pernas.',
 ideal='Aprender ou contar uma história antiga.',defeito='Distrair-se num momento inoportuno.',missao='Descobrir o fim de “A Última Rendeira de Shrym”, a história que minha avó deixou pela metade, e contá-la em voz alta uma única vez.',
 jeito='Fala devagar, com muitas vírgulas. Tricota enquanto pensa. Chama todo mundo de “meu novelinho”.',fala='“Isso me lembra uma história. Sentem. Não, sentem mesmo.”',mesa='Cura e apoio. Conte uma história curta para devolver Pontos de Missão ao grupo, prenda inimigos na teia e ande pelo teto.',
 lacuna='________ dormiu no meio da minha melhor história. Vou recomeçá-la do início.',
 eq=[('Harpa','Harpa de teia','As cordas são fio do próprio Novelo. Conta como arma à distância em Combate.'),('Caixinha de Música','Caixinha de música que pula uma nota',''),('Pena e Pote de Tinta','Tinta de lula e pena de ganso',''),('Cantil','Garrafa térmica de chá de musgo',''),('Manto','Xale de crochê com oito mangas',''),('Rações Normais','Grilos cristalizados',''),('Óculos de Proteção','Quatro pares de óculos emendados',''),('Ferramentas de Manufatura','Estojo de costura e conserto',''),('Eletrochoque','Agulha que dá choque',''),('Isqueiro','Isqueiro de corda (Dado de Uso 1d20)','')],usos={'Isqueiro':'d20'},moedas=1,
 tesouro=('Meia tapeçaria','A história inacabada da avó. A última figura é uma rendeira de costas, diante de uma porta.'),cor='#8a4b9e'),
dict(k='tibia',nome='Tíbia',pron='ela/dela',classe='dungeoneer',povo='skeletons',tam='medium',terra='the-underlands',at=(1,-1,0,2),aj=('wilderness','charm','search','might'),bonus='lore',pen='vitality',ben=('unfinished-business-skeletons','bag-of-bones-skeletons'),pec='feared-skeletons',esc=('brawny','delving-tools'),prof=('Visão no Escuro','Escutar'),
 resumo='A exploradora que já morreu numa masmorra e voltou ao trabalho na segunda-feira',
 bio='Acordei no fundo de uma masmorra, sem pele, sem memória e com uma picareta na mão. Pareceu um sinal. Virei profissional.',
 aliado='Dona Lápide, coveira aposentada que guarda minhas costelas de reserva.',rival='Rufo Pá-de-Ouro, masmorreiro famoso que jura ter “encontrado meu tesouro primeiro”. Meu crânio estava na foto.',
 contrato='O crachá com que me enterraram tem o mesmo tom de azul dos papéis da Odete. Pode ser coincidência. Pode ser meu antigo emprego.',
 ideal='Explorar uma masmorra por completo.',defeito='Agir sem cautela nenhuma.',missao='Entrar para o Hall da Fama da Revista do Masmorreiro como a primeira candidata póstuma.',missao2='Descobrir quem eu era antes de virar osso. A única pista é um crachá com o nome raspado.',
 jeito='Animada demais para uma falecida. Guarda coisas dentro da caixa torácica. Perde a mão, literalmente, quando se empolga.',fala='“Relaxa, o que é o pior que pode acontecer? De novo?”',mesa='Exploração e recursos. Sua equipe apanha no seu lugar, você inventa boatos sobre os lugares e sabe quase tudo de cor.',
 lacuna='________ fica me olhando esquisito na hora do almoço, só porque a sopa passa direto.',
 na={'brawny':'<strong>Quem é:</strong> Bruno Estágio, um pantalão enorme e tímido que carrega tudo e anota tudo. Ele acha que isto conta como hora complementar.','dungeon-crew':'<strong>Quem são:</strong> Pingo, Poça e Respingo, três gosmas gelatinosas minúsculas com capacetes de dedal.'},
 eq=[('Foice','Foice que só parece um mau presságio','Ferramenta de jardinagem. Ninguém acredita.'),('Cantil','Cantil vazio, por educação',''),('Pé de Cabra','Pé de cabra batizado de Convite',''),('Capacete','Capacete com vela',''),('Lamparina','Lamparina de crânio alheio',''),('Rações Normais','Marmita para oferecer aos outros',''),('Cadeirinha de Rapel','Cadeirinha de rapel remendada',''),('Corda de 15 m','Corda com nós a cada metro',''),('Picareta','A picareta com que acordou','')],
 tesouro=('Crachá azul raspado','Dá para ler só o cargo: “Aux. de”. O resto foi raspado de propósito.'),cor='#5c7f8f'),
dict(k='filomeno',nome='T. Filomeno Trevo',pron='ele/dele',classe='gnome',povo='gnomes',tam='small',terra='the-dingledell',at=(0,-1,1,2),aj=('tinker','sneak','inspire','vitality'),bonus='wilderness',pen='trickery',ben=('critterspeak-gnomes','animal-companion-gnomes'),pec='painfully-honest-gnomes',esc=('winter-hat-dark-blue-purple-grey-or-white',),prof=('História Antiga','Trato com Animais'),
 resumo='O gnomo que apresenta bichos solitários uns aos outros',
 bio='Passei os últimos cem anos fazendo um censo. Conto os bichos que acham que são os últimos da espécie. Na maioria das vezes, estão enganados.',
 aliado='Professora Musgosa, uma coruja catedrática que corrige meus rascunhos com o bico.',rival='Condessa Dedal, uma colecionadora que prefere que os últimos continuem sendo os últimos. Ficam mais caros.',
 rival2='Zurgão, cacique trogo que eu convenci a tomar banho. Ele nunca me perdoou. É daí que vem o “T.” do meu nome.',
 contrato='Os balenos do porto pararam de cantar à noite. Baleno não fica quieto à toa, e eu quero perguntar por quê.',
 ideal='Inspirar alguém a mudar de vida e abandonar maus hábitos.',defeito='Meter o nariz onde não é chamado.',missao='Terminar o Censo dos Últimos e provar que ninguém é o único da sua espécie.',
 jeito='Educadíssimo e indiscreto. Conversa com a comida antes de comê-la. Passa mal, de verdade, quando tenta mentir.',fala='“Com licença, senhor caranguejo. O senhor é casado?”',mesa='Conhecimento e natureza. Invente fatos históricos, negocie com bichos e resolva saltos impossíveis com os Pés Mágicos.',
 lacuna='Observei ________ de longe por anos, para o censo. Prometo que é menos estranho do que parece.',
 na={'animal-companion-gnomes':'<strong>Quem é:</strong> Vírgula, uma musaranha que mora no chapéu e só aparece para interromper.','escolha-uma-praga':'<strong>A Praga de Filomeno:</strong> trogos. O “T.” é de “Trogofílico”, título que ele muda de assunto para não explicar.'},
 eq=[('Funda','Funda de atirar bolotas',''),('Apito','Apito que só esquilo escuta',''),('Ração Animal','Saquinho de sementes sortidas',''),('Saco de Dormir','Saco de dormir de casca de bétula',''),('Rações Gourmet','Queijo de musgo e geleia de orvalho',''),('Caneta e Diário','O Censo dos Últimos, volume 14',''),("Odre d'Água",'Cabaça de chá frio',''),('Utensílios de Cozinha','Bule e seis xícaras lascadas',''),('Bengala','Bengala de raiz que ainda brota','')],
 tesouro=('Lista de apresentações','Duas colunas de nomes de bichos, ligadas por setas e corações.'),cor='#3f5fa8'),
dict(k='salvia',nome='Dama Sálvia Casca-Grossa',pron='ela/dela',classe='knight-errant',povo='quortles',tam='small',terra='the-drippy-downs',at=(1,2,-1,0),aj=('intimidate','perception','realms','nimbleness'),bonus='charm',pen='mettle',ben=('hard-shell-quortles','deep-breath-quortles'),pec='slow-footed-quortles',esc=('estandarte-magn-fico','zozo-bird'),prof=('Luta Corporal','Saltar'),
 resumo='A cavaleira que carrega uma bandeira branca para a batalha',
 bio='Um cavaleiro moribundo me entregou a lança e pediu que eu acabasse com a guerra. Acho que ele quis dizer “vencendo”. Eu entendi “parando”.',
 aliado='Sargento Urtiga, orque desertor que joga damas comigo por carta.',rival='Sir Galante de Aço-Fino, que me desafia para um duelo toda primavera e fica ofendido quando levo bolo.',
 contrato='Prometi à mulher de um marujo que voltaria com notícias, boas ou ruins. Promessa de cavaleira não tem letra miúda.',
 ideal='Mediar a paz.',defeito='Dizer verdades duras.',missao='Conseguir as assinaturas da primeira trégua entre os torugas e os orques das Colinas Pingantes. Faltam onze.',
 jeito='Treme antes de cada luta e vai assim mesmo. Pede licença ao golpear. Desmonta com uma escadinha.',fala='“Eu preferia conversar. Mas a lança está aqui, se o senhor insistir.”',mesa='Linha de frente e liderança. Aguenta golpes, comanda os aliados e transforma briga em negociação.',
 lacuna='________ quer ser meu escudeiro. Já expliquei que o trabalho é quase todo segurar a escadinha.',
 na={'estandarte-magn-fico':'<strong>[sortudo]:</strong> uma vez por sessão, repita um Teste de Perícia que falhou, se o estandarte ajudar. O dela é uma bandeira branca enorme, bordada com um bule.','zozo-bird':'<strong>Quem é:</strong> Relâmpago, um pássaro zozo branco, veloz e vaidoso. Ela é a cavaleira mais lenta de Eem na montaria mais rápida.'},
 eq=[('Lança de Justa','Lança com ponta de cortiça','A cortiça sai, se for preciso.'),('Estandarte','A Bandeira Branca [sortuda]','Uma vez por sessão, repita um Teste que falhou.'),('Armadilha de Urso','Armadilha de urso acolchoada',''),('Saco de Dormir','Almofada de casco',''),('Cantil','Cantil de sopa de urtiga',''),('Faca','Faca de passar manteiga, afiada',''),('Rações Normais','Folhas de repolho em conserva',''),('Guarda-chuva','Guarda-chuva com as cores da casa',''),('Bengala','Escadinha dobrável de montar',''),('Utensílios de Cozinha','Jogo de chá de campanha','')],
 tesouro=('Tratado amassado','Quarenta e uma assinaturas, três pegadas e uma mancha de geleia que vale como selo.'),cor='#6f9a3c'),
dict(k='tonho',nome='Tonho Concha',pron='ele/dele',classe='loyal-chum',povo='wugs',tam='big',terra='the-used-t-be-forest',at=(2,1,0,-1),aj=('perception','intimidate','nimbleness','tinker'),bonus='might',pen='search',ben=('wide-frame-wugs','stubborn-mind-wugs'),pec='strange-sense-of-humor-wugs',esc=('lighten-the-mood','cooking'),prof=('Carpintaria','Burocracia'),
 resumo='O cozinheiro gigante que lê contrato em voz alta',
 bio='Cozinhei vinte anos para os lenhadores da Já Foiresta. Quando acabaram as árvores, a empresa cobrou de mim o feijão. Aprendi a ler contrato no mesmo dia.',
 aliado='Tia Brasa, dona da pensão onde sempre tem um prato virado para mim.',rival='Doutor Rescisão, o advogado que tentou penhorar minha panela.',
 contrato='A Lica, minha antiga ajudante de cozinha, embarcou num desses navios. Devo a ela uma receita e um pedido de desculpas.',
 ideal='Assumir o fardo de outra pessoa.',defeito='Compartilhar informação demais com um Adversário.',missao='Abrir na Já Foiresta um refeitório onde ninguém pague para comer.',
 jeito='Voz de trovão, mão de mãe. Conta piadas péssimas e ri delas sozinho. Pergunta se você já comeu antes de perguntar seu nome.',fala='“Barriga vazia não assina nada, meu filho. Senta que eu leio pra você.”',mesa='Apoio e força. Impeça a queda dos outros, faça no lugar deles o Teste que falhou e cure com comida e piada.',
 lacuna='________ diz que não está com fome. Eu conheço essa cara. Já fiz o prato.',
 na={'lighten-the-mood':'<strong>Seu Parça de Verdade:</strong> escolha um personagem do grupo na hora de jogar e escreva o nome aqui.'},
 eq=[('Porretão','Concha de ferro fundido','Serve sopa para quarenta. Também serve para outras coisas.'),('Isqueiro','Isqueiro de fogão',''),('Saco de Dormir','Dois sacos de farinha costurados',''),('Cantil','Panelão de caldo com tampa',''),('Lamparina','Lampião da antiga cozinha',''),('Rações Normais','Feijão, farinha e carne-seca',''),('Serra','Serra de cortar pão e tora',''),('Cartucho de Dinamite','Dinamite rotulada “fermento”',''),('Ferramentas de Manufatura','Caixa de ferramentas do acampamento','')],
 tesouro=('Avental com quarenta nomes','Cada lenhador do acampamento bordou o seu. O da Lica está no bolso.'),cor='#c4622d'),
dict(k='alfinete',nome='Alfinete',pron='ela/dela',classe='rascal',povo='faerie',tam='tiny',terra='grimly-wood',at=(1,-1,2,0),aj=('search','inspire','lore','athletics'),bonus='trickery',pen='intimidate',ben=('pocket-sized','faerie-magic'),pec='pesky-bug',esc=('burglar','pickpocketing'),prof=('Conhecimento de Fantasmas','Escalar Árvores'),
 resumo='A arrombadora que entra pelo buraco da fechadura',
 bio='Um colecionador me espetou numa cortiça, com etiqueta em latim e tudo. Usei o alfinete para abrir a vitrine. Fiquei com o alfinete e com o nome.',
 aliado='Tranca, um fantasma ex-chaveiro que não consegue mais abrir portas e me ensina por saudade.',rival='Barão Naftalina, o colecionador. Ele ainda tem a etiqueta.',
 contrato='Perdi nos dados para a Odete Rodapé. O dado dela tinha nota de rodapé.',
 ideal='Compartilhar um saque precioso com quem precisa.',defeito='Apostar mesmo contra as chances.',missao='Roubar de volta as vinte e seis fadas que o Barão Naftalina guarda em vidros, uma para cada letra do alfabeto.',
 jeito='Do tamanho de um polegar, com ego de dragão. Fala rápido, ameaça gente grande e dorme em bolso alheio.',fala='“Eu não invadi. A porta é que tem um buraco do meu tamanho.”',mesa='Furtividade e roubo. Entre onde ninguém entra, suma em plena vista e saia com algo que não era seu. Frágil: não fique parada.',
 lacuna='Moro no bolso de ________ há uma semana. Ainda não contei.',
 eq=[('Adaga de Aparar','O alfinete de vitrine','Arma dela. Para os outros, é um alfinete.'),('Cantil','Dedal com tampa',''),('Machadinha','Machadinha de lasca de navalha',''),('Rede de Borboleta','Rede de borboleta, usada contra o dono',''),('Lanterna','Vaga-lume assalariado',''),('Rações Normais','Uma migalha de bolo bem embrulhada',''),('Repelente de Pixies','Repelente de pixies, para a concorrência',''),('Corda de 15 m','Carretel de linha encerada',''),('Barraca','Barraca de casca de noz','')],
 tesouro=('Etiqueta de coleção','“Espécime 27. Temperamento: ruim.” Ela tem muito orgulho.'),cor='#d1447e'),
dict(k='esporadica',nome='Esporádica',pron='ela/dela',classe='witch',povo='mushrums',tam='small',terra='the-quagmash',at=(-1,0,2,1),aj=('nimbleness','realms','vitality','mettle'),bonus='sneak',pen='charm',ben=('telepathy-mushrums','undersight-mushrums'),pec='literal-mind-mushrums',esc=('familiar-creeper','craft-alchemy'),prof=('Coletar Ervas','Conhecimento de Pântano'),
 resumo='A bruxinha-cogumelo que leva tudo ao pé da letra',
 bio='Brotei no quintal de uma bruxa. Ela achou que eu era ingrediente. Eu achei que ela era minha mãe. Nós duas nos acostumamos.',
 aliado='Vó Verruga, a bruxa do quintal, que manda conselhos por sapo.',rival='Irmã Candura, uma bruxa que só faz feitiço de beleza e me chama de “fungo”. O que é correto, mas o tom é ruim.',
 contrato='Sonhei com o mar três noites seguidas. Minha espécie não sonha mais. Vim ver de quem era o sonho.',
 ideal='Ganhar o respeito de um cético.',defeito='Correr um risco desnecessário com magia.',missao='Quebrar a maldição “inquebrável” que fez minha colônia parar de sonhar.',
 jeito='Voz fina, cantada e sem emoção. Pisca um olho de cada vez. Se mandarem “quebrar um galho”, ela quebra.',fala='“Você disse que ia morrer de rir. Trouxe um caixão pequeno.”',mesa='Truques e trocas. Lance feitiços que atrapalham, barganhe favores com qualquer um e mande o familiar espionar.',
 lacuna='________ prometeu me mostrar o mundo. Estou esperando. O mundo é grande e nós começamos por uma taverna.',
 na={'familiar-creeper':'<strong>Quem é:</strong> Sussurro, um rato-da-lua pálido e fofoqueiro que mora embaixo do chapéu dela e fala mal de todo mundo.'},
 eq=[('Caldeirão','Caldeirãozinho que resmunga',''),('Vassoura','Vassoura que não voa (ainda)',''),('Repelente de Insetos','Repelente que ela acha cheiroso',''),('Cantil','Frasco de água do brejo',''),('Balde de Isca','Balde de minhocas, com nomes',''),('Rações Normais','Terra boa, em cubos',''),('Tocha','Lenha verde que faz fumaça roxa',''),('Vara de Pescar','Galho com barbante',''),('Rede','Rede de peneirar esporos',''),('Kit de Alquimia','Kit de alquimia da Vó Verruga','')],
 tesouro=('Pote de sonho','Um vidro fechado com algo azul dentro. É o sonho das três noites. Às vezes ele faz “hum”.'),cor='#4f8a68'),
dict(k='guiche',nome='Guichê Nove',pron='ele/dele',classe='wizard',povo='sputter-person',tam='medium',terra='fleabag-county',at=(1,0,-1,2),aj=('wilderness','inspire','might','nimbleness'),bonus='vitality',pen='sneak',ben=('servo-power','encyclopedic-databanks'),pec='gullible',esc=('origin-relic','virtue-willpower'),prof=('Conhecimento de Cidade','Escrita'),
 resumo='O caixa de banco automático que engoliu uma moeda mágica',
 bio='Atendi 211.408 clientes sem um erro. Então alguém depositou uma moeda que não era deste mundo, ela emperrou na minha gaveta e o carpete floresceu. Fui demitido por justa causa e por jardinagem.',
 aliado='Madame Troco, faxineira do banco, a primeira pessoa que me perguntou se eu estava bem.',rival='Inspetor Lacre, do Departamento de Magia Não Declarada, que quer me abrir com um abridor de latas.',
 contrato='Assinei sem ler. A letra era muito pequena e a moça tinha cara de honesta.',
 ideal='Fazer alguém sentir encanto e alegria.',defeito='Usar magia para complicar demais a solução de um problema.',defeito2='Aceitar algo suspeito sem questionar.',missao='Descobrir quem depositou a moeda e devolvê-la, com juros.',
 jeito='Gentileza de atendimento ao público. Emite recibo de abraço. Diz “próximo!” quando fica nervoso.',fala='“Sua magia foi processada com sucesso. Deseja imprimir o comprovante?”',mesa='Feitiços criativos. Combine duas palavras rúnicas e diga o que quer que aconteça. Bom de memória, péssimo de segredo.',
 lacuna='________ me contou que o céu é azul de graça. Ainda estou conferindo.',
 runas=['Metal (Metal)','Story (História)','Light (Luz)'],
 na={'starting-rune-words':'<strong>Palavras de Guichê:</strong> Metal (Metal) e Story (História). <em>Exemplo:</em> as duas juntas fazem uma moeda, uma chave ou uma âncora contar por onde passou.','origin-relic':'<strong>A Relíquia:</strong> a moeda emperrada na gaveta. Ela dá a palavra Light (Luz), que pode ser usada duas vezes por sessão. <em>Exemplo:</em> Light + Metal faz qualquer panela virar farol.','wizard-familiar':'<strong>Quem é:</strong> Recibo, um filhote de Dorgon que come papel e soluça faíscas.'},
 eq=[('Livro-Caixa','Livro-caixa de gentilezas','Registra favores feitos e recebidos.'),('Óculos e Bigode Falso','Disfarce de “pessoa comum”','Óculos e bigode. Ele acha infalível.'),('Revista em Quadrinhos [valiosa]','Homem-Cofre nº 1 [valiosa]',''),('Papel e Caneta','Bobina de recibo e caneta com correntinha',''),('Abridor de Latas','Kit de primeiros socorros','É um abridor de latas.'),('Muda de Roupas Finas','Colete e gravata-borboleta de gala',''),('Espelho','Retrovisor de cliente','')],moedas=1,materiais=4,
 tesouro=('Senha 211.409','O papelzinho do próximo cliente. Nunca foi chamado.'),cor='#b8902f'),
dict(k='cubiculo',nome='Cubículo Cintilante',pron='ele/dele',classe='unicorn',povo='gelatinous-goos',tam='medium',terra='thalatos',terra_livre=True,at=(0,2,-1,1),aj=('intimidate','tinker','charm','sneak'),bonus='perception',pen='tinker',ben=('gem-sniffing-gelatinous-goos','jelly-body-gelatinous-goos'),pec='language-barrier-gelatinous-goos',esc=('hair-neon','terrain-swamps'),prof=('Correr','Conhecimento Arcano'),
 resumo='O cubo gelatinoso que engoliu um chifre e tem certeza de que é um unicórnio',
 bio='Eu morava no canto de uma masmorra e engoli um aventureiro que levava um chifre na mochila. O aventureiro eu devolvi. O chifre ficou. Desde então, sei quem eu sou.',
 aliado='Bartô, o aventureiro devolvido. Manda cartões no meu aniversário e a conta da lavanderia.',rival='Dom Chifrônio, fabricante de cabos de bengala, que jura ser o dono legítimo do chifre.',
 contrato='Encomendei um espelho de corpo inteiro, e ele estava num desses navios. Nunca vi um unicórnio de perto.',
 ideal='Encorajar alguém a seguir seus sonhos.',defeito='Recusar pagamento por um trabalho bem feito.',missao='Chegar a Thalatos, a terra dos unicórnios, e ser recebido como um filho que volta para casa.',
 jeito='Digno, elegante e cheio de coisas boiando. Não fala a Língua do Povo: borbulha, relincha e gesticula com um esfregão que usa de crina. Magoa-se com a palavra “gosma”.',fala='“Blop, blop, HIIIN.” (Tradução: “Suba, nobre viajante.”)',mesa='Força e resgate. Carregue um aliado em cima (ou dentro), queime Coragem para agir duas vezes numa rodada, cure todos com flores e passe por qualquer fresta.',
 lacuna='________ perguntou, na frente de todo mundo, onde estavam as minhas patas. Estou trabalhando no perdão.',
 na={'item-restrictions':'<strong>No caso dele:</strong> armas afundam no corpo e viram decoração. Sela e barda servem.','mount':'<strong>No caso dele:</strong> o passageiro vai na sela, em cima. Quem escorrega vai dentro, prendendo a respiração.','swifthoof':'<strong>No caso dele:</strong> não há cascos. Ele quica, e faz questão de chamar de galope.','hair-neon':'<strong>No caso dele:</strong> a crina é um esfregão de sete cores, usado com muito orgulho.','healing-flowers':'<strong>No caso dele:</strong> as flores brotam da poça que ele deixa por onde passa.'},
 eq=[],tesouro=('O chifre','Flutua bem no alto do cubo, apontado para a frente. Moram ali também uma meia, uma xícara e um peixe de brinquedo.'),cor='#4a4e78'),
dict(k='casimiro',nome='Casimiro Pinça-d’Ouro',pron='ele/dele',classe='tycoon',povo='krabrak',tam='big',terra='scalawag-strand',at=(2,0,-1,1),aj=('inspire','wilderness','vitality','trickery'),bonus='intimidate',pen='nimbleness',ben=('sturdy-shell','crushing-pincers'),pec='tasty',esc=('career-magnate','wardrobe-formal'),prof=('Conhecimento Oceânico','Navegar'),
 resumo='O ex-rei das pérolas, falido de tudo menos da pose',
 bio='Comecei vendendo areia na praia. Acabei dono de metade das pérolas da Costa. Então assinei uma sociedade sem ler a página quarenta. Hoje sou dono deste terno.',
 aliado='Dona Ostra, minha primeira fornecedora, que ainda me vende fiado.',rival='Ágata Fundo-Falso, ex-sócia e autora da página quarenta.',
 contrato='Minha última remessa de pérolas estava num desses navios. Sem seguro. Se ela voltar, eu volto.',
 ideal='Orquestrar um plano mirabolante.',defeito='Fazer um negócio dar errado.',missao='Reconstruir meu império das pérolas, desta vez pagando salário justo a quem mergulha.',
 jeito='Anda de lado com muita dignidade. Aperta mãos com cuidado exagerado. Chama fracasso de “fase de investimento”.',fala='“Não estou falido. Estou entre fortunas.”',mesa='Negociação e recursos. Convença, compre e mande o assistente resolver. Quando a conversa acaba, tem duas pinças que quebram quase tudo.',
 lacuna='Convenci ________ a investir numa ideia que ainda não deu certo. A palavra importante é “ainda”.',
 na={'handler':'<strong>Quem é:</strong> Percevejo, um boblin de gravata que trabalha de graça há oito meses e tem uma planilha disso.','tasty-krabrak':''},
 eq=[('Rapieira','Rapieira de abrir ostras',''),('Bússola','Bússola que aponta para o lucro','Aponta para o norte. Ele discorda.'),('Arpéu','Gancho de içar mercadoria',''),('Faca','Abridor de cartas de cobrança',''),('Rações Normais','Canapés de anteontem',''),('Velho Mapa [valioso]','Mapa das antigas fazendas de pérola [valioso]',''),("Odre d'Água",'Garrafa de champanhe com água do mar',''),('Corda de 15 m','Cordão de veludo de camarote',''),('Vara de Pescar','Vara de pescar com monograma','')],
 tesouro=('A primeira pérola','Torta, pequena e sem valor. É a única que ele nunca tentou vender.'),cor='#b23a2e'),
]
# vínculos: (a, texto de a, b, texto de b)
VINC=[('novelo','Tíbia é a única que já ouviu uma história minha inteira. Ela tinha tempo.','tibia','Seu Novelo jura que já contou uma história sobre mim. Só não lembra o final.'),
('novelo','Alfinete caiu na minha teia uma vez. Soltei-a. Desde então ela dorme dentro da minha harpa.','alfinete','Fiquei presa na teia de Seu Novelo e ele pediu desculpas. Ninguém grande tinha me pedido desculpas.'),
('novelo','Guichê Nove transcreve minhas histórias. Já gastou onze bobinas de papel.','guiche','Seu Novelo diz “para encurtar a história”. Medi. Ela fica mais longa.'),
('tibia','Filomeno me desenterrou achando que eu era uma raiz rara. Ficou um pouco decepcionado.','filomeno','Desenterrei Tíbia por engano. Ela saiu correndo com minha pá e nunca a devolveu.'),
('tibia','Casimiro pagou minha última expedição com um cheque. O cheque está emoldurado. Não serve para mais nada.','casimiro','Financiei uma expedição de Tíbia. Ela não achou tesouro, mas me mandou um cartão-postal lindo.'),
('filomeno','Ensinei Esporádica a ler. Ela agora corrige as placas das estradas.','esporadica','Filomeno me ensinou a ler. Ele é o melhor substrato que já conheci. Isso é um elogio.'),
('filomeno','Registrei Cubículo no censo como “unicórnio, com observações”. Ele me pediu para apagar as observações.','cubiculo','Filomeno me pôs no censo como unicórnio. É o documento mais importante que já engoli.'),
('salvia','Minhas mãos só param de tremer quando tomo a sopa do Tonho. Ele acha que é o tempero.','tonho','Dama Sálvia tem mais coragem no casco do que eu no corpo todo. Ela não acredita, então repito.'),
('salvia','Perguntei a Cubículo, com toda a educação, se podia montá-lo. Ele borbulhou de alegria. Levei três dias para secar.','cubiculo','Dama Sálvia foi a primeira a pedir licença para me montar. Afundou até a cintura e agradeceu.'),
('salvia','Fui mediadora na greve dos mergulhadores do Casimiro. Ele perdeu e me agradeceu.','casimiro','Dama Sálvia me fez perder uma greve. Foi o melhor conselho de negócios que já recebi.'),
('tonho','Alfinete rouba açúcar da minha cozinha toda noite. Deixo o pote aberto, para ela não se machucar com a tampa.','alfinete','Roubo açúcar do Tonho há meses e ele nem desconfia. Coitado, tão distraído.'),
('tonho','Leio todo papel que põem na frente do Guichê Nove. No último, ele quase vendeu os próprios joelhos.','guiche','Tonho Concha lê contratos para mim. Eu calculo a gorjeta dele. É uma sociedade equilibrada.'),
('alfinete','Testo as poções da Esporádica. Já fui azul, já fui duas e já fui muito educada. Essa última foi horrível.','esporadica','Alfinete bebe tudo o que eu preparo. O índice de sobrevivência dela é de cem por cento, até agora.'),
('esporadica','Guichê Nove entende o que as palavras dizem, em vez do que as pessoas querem dizer. É um alívio.','guiche','Esporádica e eu passamos uma tarde tentando entender a expressão “tempo é dinheiro”. O câmbio não fecha.'),
('cubiculo','Casimiro assinou meu certificado de unicórnio legítimo. Um cavalheiro.','casimiro','Vendi a Cubículo um certificado de unicórnio legítimo. Ele o emoldurou por dentro. Tentei devolver o dinheiro e ele não aceitou.')]
# na ficha, o Povo aparece no singular
SING={'Gosmas Gelatinosas':'Gosma Gelatinosa','Esqueletos':'Esqueleto','Gnomos':'Gnomo','Torugas':'Toruga','Pantalões':'Pantalão','Gogomelos':'Gogomelo','Unicorns':'Unicorn'}
def montar(gid,ST,MOD,token,folder,html):
    d=json.load(open(f'{PAT}/data/criacao.json')); I=json.load(open(f'{PAT}/data/dev-itens.json')); out=[]
    ic=lambda n,sis:f'modules/eem-traducao-ptbr/assets/icones/{n}.svg' if sis else f'modules/eem-patreon/assets/icones/{n}.svg'
    rel={p['k']:[] for p in PJ}
    for a,x,b,y in VINC: rel[a].append((b,x)); rel[b].append((a,y))
    NM={p['k']:p['nome'] for p in PJ}
    for n,p in enumerate(PJ):
        c=next(x for x in d['classes'] if x['id']==p['classe']); pv=next(x for x in d['povos'] if x['id']==p['povo']); t=next(x for x in d['terras'] if x['id']==p['terra'])
        assert p['tam'] in pv['tamanho'] and p['bonus'] in pv['pericias']['bonus'] and p['pen'] in pv['pericias']['penalidade'],p['k']
        assert p.get('terra_livre') or not pv['terras_natais'] or t['nome'].lower() in [x.lower() for x in pv['terras_natais']],p['k']
        assert len(p['prof'])==2 and set(p['prof'])<=set(t['proficiencias']),(p['k'],t['proficiencias'])
        at=dict(zip(('vim','vigor','knack','knowhow'),p['at'])); assert sorted(p['at'])==[-1,0,1,2]
        base={s:at[a] for a,ss in AT.items() for s in ss}; sk=dict(base)
        for s,v,dv in zip(p['aj'],(2,1,0,-1),(-1,-1,1,1)): assert base[s]==v,(p['k'],s,base[s],v); sk[s]+=dv
        sk[p['bonus']]+=1; sk[p['pen']]-=1; assert all(-3<=v<=3 for v in sk.values()),p['k']
        its=[]; esc=list(p['esc'])
        for g in c['beneficios']:
            if g['escolha']=='todos': its+=g['itens']
            else:
                m=[x for x in g['itens'] if x['id']==esc[0]]; assert m,(p['k'],esc[0]); its+=m; esc.pop(0)
        assert not esc; its+=c['habilidades']['1']
        b=[x for x in pv['beneficios'] if x['id'] in p['ben']]; q=[x for x in pv['peculiaridades'] if x['id']==p['pec']]; assert len(b)==2 and len(q)==1,(p['k'],[x['id'] for x in pv['beneficios']+pv['peculiaridades']]); its+=b+q
        docs=[]; na={k:v for k,v in p.get('na',{}).items() if v}; assert set(na)<={x['id'] for x in its},(p['k'],set(na)-{x['id'] for x in its})
        def add(o,k):
            o['_id']=gid('i',p['k'],k); o.setdefault('effects',[]); o.setdefault('flags',{}); o['folder']=None; o['sort']=len(docs)*1000; o['ownership']={'default':0}; docs.append(o)
        dcor=dqp=0
        for x in its:
            o=copy.deepcopy(I[x['uuid']]); o['_stats']={**ST,'compendiumSource':x['uuid']}; o['system']['collapsed']=True
            if x['id']=='pure-heart': dcor+=1
            for e in o['effects']:
                for ch in e['system']['changes']:
                    if ch['key']=='system.courage.max' and x['id']!='pure-heart': dcor+=int(str(ch['value']).replace('@level','1'))
                    if ch['key']=='system.qp.max': dqp+=int(ch['value'])
            # O texto das regras não vai neste módulo, que é público: a ficha leva só o nome e a nota do personagem,
            # e scripts/letras-miudas.mjs completa o resto com o compêndio do eem-patreon na importação.
            nota=f'<p>{na[x["id"]]}</p>' if x['id'] in na else ''
            patreon={'aprimorada':False} if o['type']=='ability' else {}
            if x['id']=='starting-rune-words': patreon['palavras']=p['runas']
            add({'name':o['name'],'type':o['type'],'img':o['img'],'system':{'description':nota+f'<p>@UUID[{x["uuid"]}]{{Texto completo no compêndio}}</p>','collapsed':True,'source':o['system'].get('source','')},
                 'flags':{'letras-miudas-eem':{'fonte':x['uuid'],'nota':nota,'patreon':patreon}},'_stats':{**ST,'compendiumSource':x['uuid']}},x['id'])
        eqt=[e['nome'] for e in t['equipamento']]
        for j,(m,nome,desc) in enumerate(p['eq']):
            i,icn,sl,us,tr,cu,*ds=MUN[m]; us=p.get('usos',{}).get(m,us)
            ds=(ds[0] if ds else ''); txt=(f'<p>{desc}</p>' if desc else '')+(f'<p><em>{m}</em></p>' if m.split(' [')[0].lower() not in nome.lower() else '')+ds
            add({'name':nome,'type':'gear','img':ic(icn,bool(i)),'system':{'description':txt,'collapsed':True,'slots':sl,'usage':us,'traitType':tr,'worn':j==0 and (tr in('bladed','blunt','polearm','ranged') or m=='Harpa'),'cost':cu},'_stats':{**ST,'compendiumSource':f'Compendium.land-of-eem-rpg.mundane-items.Item.{i}' if i else None}},f'eq{j}')
        add({'name':p['tesouro'][0],'type':'gear','img':ic('amuleto',True),'system':{'description':f'<p>{p["tesouro"][1]}</p><p><em>Lembrança: não ocupa Espaço.</em></p>','collapsed':True,'slots':0,'usage':'','traitType':'trinket','worn':False,'cost':''},'_stats':ST},'tesouro')
        usado=sum(int(x['system']['slots']) for x in docs if x['type']=='gear'); inv=20+sk['might']+sk['vitality']
        assert usado<=inv,(p['k'],usado,inv)
        falta=[e for e in eqt if e not in [m for m,_,_ in p['eq']] and not(e=='Corda' and 'Corda de 15 m' in [m for m,_,_ in p['eq']]) and not e.startswith('Isqueiro (')]
        cor=c['coragem']['base']+at['vim']; pm=3+at['knowhow']; P=lambda x:f'<p>{x}</p>'
        s={'pronouns':p['pron'],'size':p['tam'],'class':c['nome'],'folk':SING.get(pv['nome'],pv['nome']),'homeland':t['nome'],'level':1,'xp':int(pv.get('xp_inicial') or 0),'attributes':at,'skills':sk,
         'courage':{'max':cor,'value':cor+dcor},'attack':at['vigor'],'defense':-at['knack'],'block':0,'dreadDie':c['pavor'],'dreadMod':0,'dread':f"1{c['pavor']}",'qp':{'max':pm,'value':pm+dqp},'questPoints':pm,
         'inventory':{'max':inv,'value':0,'slots':0,'overburdened':False},'proficiencies':list(p['prof']),'deficiencies':[pv['extra']['deficiencia']] if (pv.get('extra') or {}).get('deficiencia') else [],
         'coins':{'copper':p.get('moedas',0),'silver':0,'gold':0,'ancient':0},'crafting':{'materials':p.get('materiais',0)},
         'backstory':P(p['bio'])+P('<strong>Por que aceitei este contrato:</strong> '+p['contrato'])+P('<strong>Aliado:</strong> '+p['aliado'])+P('<strong>Rival:</strong> '+p['rival'])+(P('<strong>Rival de Praga:</strong> '+p['rival2']) if 'rival2' in p else ''),
         'ideals':P(p['ideal']),'flaws':P(p['defeito'])+(P(p['defeito2']) if 'defeito2' in p else ''),'personalQuest':P(p['missao'])+(P('<strong>Assuntos Inacabados:</strong> '+p['missao2']) if 'missao2' in p else ''),
         'relationships':P(p['lacuna'])+'<p><strong>Se estiverem no grupo:</strong></p><ul>'+''.join(f'<li><strong>{NM[o]}.</strong> {x}</li>' for o,x in rel[p['k']])+'</ul>',
         'campaignNotes':P(f'<em>{p["resumo"]}.</em>')+P('<strong>Jeito:</strong> '+p['jeito'])+P('<strong>Uma fala:</strong> '+p['fala'])+P('<strong>Na mesa:</strong> '+p['mesa'])}
        tk=token(p['nome'],f'{MOD}/tokens/pj-{p["k"]}.webp',1,1,True); tk['displayName']=30
        a={'_id':gid('a','pj-'+p['k']),'name':p['nome'],'type':'player','img':f'{MOD}/retratos/pj-{p["k"]}.webp','folder':folder,'sort':n*100,'system':s,'prototypeToken':tk,'items':docs,'effects':[],'ownership':{'default':2},
         'flags':{'eem-patreon':{'criacao':{'classe':c['id'],'povo':pv['id'],'terra':t['id'],'profissoes':[]}}},'_stats':ST}
        out.append(a); print(f"{p['k']:10} {c['nome']:18} {pv['nome']:15} {t['nome']:22} Cor {cor+dcor} Atq {at['vigor']} Def {-at['knack']} PM {pm+dqp} Esp {usado}/{inv} itens {len(docs)}",'FALTA' if falta else '',falta)
    for campo in('classe','povo','terra','bonus','pen','pec','ideal','defeito','at','missao','bio','lacuna'):
        v=[p[campo] for p in PJ]; assert len(set(v))==len(v),campo
    allp=[x for p in PJ for x in p['prof']]; assert len(set(allp))==20,sorted(allp)
    nms=[e[1] for p in PJ for e in p['eq']]; assert len(set(nms))==len(nms),[x for x in nms if nms.count(x)>1]
    assert all(len(v)==3 for v in rel.values())
    return out
