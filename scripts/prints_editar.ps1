# Edita os prints novos da plataforma (saida/prints_novos/bruto_*.jpg) para os artigos com imagem quebrada:
# recorta, cobre dados pessoais e o cursor, e marca em vermelho onde clicar. Gera PNG em saida/prints_novos/.
# Uso: powershell -File scripts/prints_editar.ps1
Add-Type -AssemblyName System.Drawing
$pasta = Join-Path (Split-Path $PSScriptRoot -Parent) "saida\prints_novos"

function Editar($bruto, $saida, $recorte, $marcas, $cobrir) {
    $img = [System.Drawing.Bitmap]::FromFile((Join-Path $pasta $bruto))
    $g = [System.Drawing.Graphics]::FromImage($img)
    $g.SmoothingMode = "AntiAlias"
    foreach ($c in $cobrir) {   # c = x1,y1,x2,y2,xAmostra,yAmostra (cor de fundo tirada do próprio print)
        $cor = $img.GetPixel($c[4], $c[5])
        $g.FillRectangle((New-Object System.Drawing.SolidBrush $cor), $c[0], $c[1], $c[2] - $c[0], $c[3] - $c[1])
    }
    $caneta = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(229, 50, 45)), 3
    foreach ($m in $marcas) {
        [single]$r = 8; [single]$x = $m[0]; [single]$y = $m[1]; [single]$w = $m[2] - $m[0]; [single]$h = $m[3] - $m[1]
        [single]$d = 2 * $r
        $p = New-Object System.Drawing.Drawing2D.GraphicsPath
        $p.AddArc($x, $y, $d, $d, [single]180, [single]90); $p.AddArc($x+$w-$d, $y, $d, $d, [single]270, [single]90)
        $p.AddArc($x+$w-$d, $y+$h-$d, $d, $d, [single]0, [single]90); $p.AddArc($x, $y+$h-$d, $d, $d, [single]90, [single]90)
        $p.CloseFigure(); $g.DrawPath($caneta, $p)
    }
    $ret = New-Object System.Drawing.Rectangle $recorte[0], $recorte[1], ($recorte[2]-$recorte[0]), ($recorte[3]-$recorte[1])
    $final = $img.Clone($ret, $img.PixelFormat)
    $final.Save((Join-Path $pasta $saida), [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $img.Dispose(); $final.Dispose()
    Write-Output "$saida ok"
}

# 273 e demais integrações do ShopBot: menu lateral "Agentes de IA" + botão "+ Criar novo"
Editar "bruto_agentes_lista.jpg" "agentes-criar-novo.png" @(0,0,1450,560) @(@(46,316,236,351), @(1136,95,1256,134)) @()
# 283: Analytics do agente > Histórico de mensagens
Editar "bruto_historico.jpg" "agente-historico-mensagens.png" @(0,0,1450,470) (,@(368,161,641,200)) @()
# 236 (1/2): menu do usuário > Minha Conta (nome da pessoa e cursor cobertos)
Editar "bruto_menu_usuario.jpg" "menu-minha-conta.png" @(0,440,420,736) (,@(53,565,253,592)) @(@(60,510,250,530,150,545), @(226,572,252,604,215,571))
# 236 (2/2): Informações da Empresa > Idioma > Salvar alterações
Editar "bruto_empresa.jpg" "empresa-idioma.png" @(240,20,1450,480) @(@(562,104,752,140), @(900,283,1414,340), @(1271,425,1414,462)) @()

# Segunda leva (19/11/2026). Telas do agente com zoom de 72% na página, para caber a etapa inteira.
# 271, 285: etapa 1 do agente (identificador, Para e-commerce, mensagem padrão, Salvar e Avançar) - formulário vazio, nada salvo
Editar "bruto_agente_etapa1.jpg" "agente-etapa1-ecommerce.png" @(470,20,1260,640) @(@(703,184,1237,230), @(709,321,967,386), @(703,516,1237,582), @(1146,592,1241,623)) (,@(1080,498,1110,524,1060,492))
# 285: etapas 3, 4 e 5 (agente de teste "Teste Shopbot", só navegação)
Editar "bruto_agente_conteudo.jpg" "agente-etapa-conteudo.png" @(470,20,1260,480) @(@(482,144,680,171), @(696,180,1242,422)) @()
Editar "bruto_agente_testar.jpg" "agente-etapa-testar.png" @(470,20,1260,710) (,@(482,176,680,201)) (,@(1100,510,1122,538,1130,545))
Editar "bruto_agente_fluxo.jpg" "agente-etapa-fluxo.png" @(470,20,1260,330) @(@(482,207,680,233), @(722,253,834,281)) @()
# 248: editor do fluxo de teste 191301 (Qualifique seus Leads > Ver melhores chamadas) e o pop-up, nada gerado nem salvo
Editar "bruto_fluxo_chamada.jpg" "fluxo-ver-melhores-chamadas.png" @(240,90,1440,600) @(@(815,104,980,232), @(382,545,574,580)) (,@(1090,114,1118,146,1080,110))
Editar "bruto_popup_chamadas.jpg" "fluxo-chamadas-geradas-ia.png" @(395,124,1173,614) @(@(409,184,640,238), @(665,255,1162,289)) @()
# 251: bloco Agente IA adicionado no fluxo de teste só para o print (descartado, fluxo não foi salvo)
Editar "bruto_bloco_ia.jpg" "fluxo-bloco-agente-ia.png" @(390,125,1405,520) (,@(439,143,547,174)) @()
Editar "bruto_condicional.jpg" "fluxo-condicional-intencao.png" @(390,90,1405,290) (,@(438,141,1357,174)) @()
Editar "bruto_intencao.jpg" "fluxo-analise-intencao.png" @(390,285,1405,640) (,@(453,392,897,512)) @()
