import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        context = browser.contexts[0]
        page = context.pages[0]

        print("🌐 Conectado ao navegador com sucesso!")
        input("\n👉 Deixe o Edge aberto na tela inicial do ChatGPT e pressione ENTER aqui...")

        deletados = 0
        letra_alvo = "t" 

        while True:
            await page.wait_for_timeout(2000)

            linhas_chat = await page.locator("li").filter(has=page.locator("a[href*='/c/']")).all()
            
            linha_alvo = None
            titulo_alvo = ""

            for linha in linhas_chat:
                link = linha.locator("a").first
                texto = await link.inner_text()
                
                if texto:
                    titulo_limpo = texto.strip()
                    if titulo_limpo.lower().startswith(letra_alvo.lower()):
                        linha_alvo = linha
                        titulo_alvo = titulo_limpo
                        break

            if not linha_alvo:
                print(f"\n✅ Varredura concluída! Nenhum chat começando com '{letra_alvo.upper()}' foi encontrado.")
                print(f"🏆 Total de chats deletados: {deletados}")
                break

            print(f"\n--------------------------------------------------")
            print(f"Processando chat: '{titulo_alvo}'")

            try:
                # 1. Ativa o chat
                print("1️⃣ Ativando o chat...")
                link_chat = linha_alvo.locator("a").first
                await link_chat.scroll_into_view_if_needed()
                await link_chat.click(force=True)
                await page.wait_for_timeout(1000)

                # 2. Passa o mouse para revelar botões
                print("2️⃣ Revelando os botões na lateral...")
                await linha_alvo.hover(force=True)
                await page.wait_for_timeout(800)

                # Pega todos os botões que estão DENTRO dessa linha (Arquivar, Fixar, Três pontinhos)
                botoes = await linha_alvo.locator("button").all()
                
                if not botoes:
                    print("⚠️ Nenhum botão encontrado na linha. Pulando...")
                    continue

                # O último botão da linha é sempre o de opções (...)
                botao_opcoes = botoes[-1]
                
                # O TRUQUE: Clicar via JavaScript direto no navegador (ignora qualquer barreira na tela)
                print("3️⃣ Clicando nos 3 pontinhos...")
                await botao_opcoes.evaluate("node => node.click()")
                await page.wait_for_timeout(1000) # Espera o menu abrir

                # 3. Busca a opção "Excluir"
                print("4️⃣ Clicando na opção 'Excluir' do menu...")
                opcao_excluir = page.locator("[role='menuitem']").filter(has_text="Excluir").first
                
                if await opcao_excluir.count() == 0:
                    opcao_excluir = page.get_by_text("Excluir", exact=True).last
                
                # Clica na opção Excluir via JavaScript também
                await opcao_excluir.evaluate("node => node.click()")
                await page.wait_for_timeout(1000) 

                # 4. Confirmação Final no Pop-up Vermelho
                print("5️⃣ Confirmando a exclusão no pop-up central...")
                dialog = page.locator("div[role='dialog']")
                
                if await dialog.count() > 0:
                    btn_confirmar = dialog.locator("button").filter(has_text="Excluir").first
                else:
                    btn_confirmar = page.get_by_text("Excluir", exact=True).last
                
                await btn_confirmar.evaluate("node => node.click()")
                
                deletados += 1
                print(f"✅ Sucesso! O chat '{titulo_alvo}' foi apagado.")
                
                await page.wait_for_timeout(2000) 

            except Exception as e:
                # Agora se der erro, vamos saber em qual passo travou!
                print(f"❌ Erro! O fluxo falhou. Verifique os passos acima.")
                print(f"Detalhe técnico: {str(e).splitlines()[0]}")
                print("⏳ Apertando ESC para limpar a tela e tentando o próximo...")
                await page.keyboard.press("Escape")
                await page.wait_for_timeout(1000)
                continue

if __name__ == "__main__":
    asyncio.run(main())