import random
import sys
import pygame

# Inicialização
pygame.init()

LARGURA = 800
ALTURA = 600
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Space Shooter Arcade")

relogio = pygame.time.Clock()
FPS = 60

# Cores
PRETO = (15, 15, 30)
BRANCO = (255, 255, 255)
AZUL_NAVE = (50, 150, 255)
VERMELHO_INIMIGO = (255, 60, 60)
AMARELO_LASER = (255, 255, 0)
COR_TEXTO = (255, 220, 50)

fonte = pygame.font.SysFont("arial", 22)
fonte_grande = pygame.font.SysFont("arial", 48, bold=True)


class Jogador:

  def __init__(self):
    self.largura = 50
    self.altura = 40
    self.x = LARGURA // 2 - self.largura // 2
    self.y = ALTURA - 70
    self.velocidade = 6
    self.rect = pygame.Rect(self.x, self.y, self.largura, self.altura)

  def mover(self, teclas):
    if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
      self.x -= self.velocidade
    if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
      self.x += self.velocidade

    if self.x < 0:
      self.x = 0
    elif self.x > LARGURA - self.largura:
      self.x = LARGURA - self.largura

    self.rect.x = self.x

  def desenhar(self, superficie):
    pontos = [
        (self.x + self.largura // 2, self.y),
        (self.x, self.y + self.altura),
        (self.x + self.largura, self.y + self.altura),
    ]
    pygame.draw.polygon(superficie, AZUL_NAVE, pontos)


class Laser:

  def __init__(self, x, y):
    self.largura = 4
    self.altura = 12
    self.x = x - self.largura // 2
    self.y = y
    self.velocidade = 10
    self.rect = pygame.Rect(self.x, self.y, self.largura, self.altura)

  def mover(self):
    self.y -= self.velocidade
    self.rect.y = self.y

  def desenhar(self, superficie):
    pygame.draw.rect(superficie, AMARELO_LASER, self.rect)


class Inimigo:

  def __init__(self):
    self.largura = 40
    self.altura = 35
    self.x = random.randint(0, LARGURA - self.largura)
    self.y = random.randint(-80, -40)
    self.velocidade = random.uniform(2.0, 4.5)
    self.rect = pygame.Rect(self.x, self.y, self.largura, self.altura)

  def mover(self):
    self.y += self.velocidade
    self.rect.y = self.y

  def desenhar(self, superficie):
    pygame.draw.rect(superficie, VERMELHO_INIMIGO, self.rect, border_radius=5)


def criar_estrelas():
  return [
      (
          random.randint(0, LARGURA),
          random.randint(0, ALTURA),
          random.choice([1, 2]),
      )
      for _ in range(50)
  ]


def main():
  estrelas = criar_estrelas()
  jogador = Jogador()
  tiros = []
  inimigos = []
  pontuacao = 0
  vidas = 3
  contador_inimigo = 0
  jogo_ativo = True

  rodando = True
  while rodando:
    for evento in pygame.event.get():
      if evento.type == pygame.QUIT:
        pygame.quit()
        sys.exit()

      if evento.type == pygame.KEYDOWN:
        if evento.key == pygame.K_SPACE and jogo_ativo:
          tiros.append(Laser(jogador.x + jogador.largura // 2, jogador.y))
        elif evento.key == pygame.K_r and not jogo_ativo:
          jogador = Jogador()
          tiros.clear()
          inimigos.clear()
          pontuacao = 0
          vidas = 3
          jogo_ativo = True
        elif evento.key == pygame.K_ESCAPE:
          pygame.quit()
          sys.exit()

    teclas = pygame.key.get_pressed()

    if jogo_ativo:
      jogador.mover(teclas)

      # Gerar inimigos
      contador_inimigo += 1
      if contador_inimigo > 40:
        inimigos.append(Inimigo())
        contador_inimigo = 0

      # Mover tiros
      for tiro in tiros[:]:
        tiro.mover()
        if tiro.y < 0:
          tiros.remove(tiro)

      # Mover inimigos e checar colisões
      for inimigo in inimigos[:]:
        inimigo.mover()

        # Inimigo passou da tela (perde vida)
        if inimigo.y > ALTURA:
          inimigos.remove(inimigo)
          vidas -= 1
          if vidas <= 0:
            jogo_ativo = False

        # Colisão jogador com inimigo
        if jogador.rect.colliderect(inimigo.rect):
          inimigos.remove(inimigo)
          vidas -= 1
          if vidas <= 0:
            jogo_ativo = False

        # Colisão tiro com inimigo
        for tiro in tiros[:]:
          if tiro.rect.colliderect(inimigo.rect):
            if tiro in tiros:
              tiros.remove(tiro)
            if inimigo in inimigos:
              inimigos.remove(inimigo)
            pontuacao += 1
            break

    # Desenho
    tela.fill(PRETO)
    for ex, ey, tamanho in estrelas:
      pygame.draw.circle(tela, BRANCO, (ex, ey), tamanho)

    jogador.desenhar(tela)
    for tiro in tiros:
      tiro.desenhar(tela)
    for inimigo in inimigos:
      inimigo.desenhar(tela)

    # HUD
    txt_pontos = fonte.render(f"Pontos: {pontuacao}", True, COR_TEXTO)
    txt_vidas = fonte.render(f"Vidas: {vidas}", True, (255, 80, 80))
    tela.blit(txt_pontos, (20, 20))
    tela.blit(txt_vidas, (20, 50))

    if not jogo_ativo:
      overlay = pygame.Surface((LARGURA, ALTURA))
      overlay.set_alpha(160)
      overlay.fill(PRETO)
      tela.blit(overlay, (0, 0))

      msg_over = fonte_grande.render("GAME OVER", True, (255, 60, 60))
      msg_rec = fonte.render(
          "Pressione 'R' para Recomeçar ou 'ESC' para Sair", True, BRANCO
      )
      msg_pts = fonte.render(f"Pontuação Final: {pontuacao}", True, COR_TEXTO)

      tela.blit(
          msg_over, (LARGURA // 2 - msg_over.get_width() // 2, ALTURA // 2 - 50)
      )
      tela.blit(
          msg_pts, (LARGURA // 2 - msg_pts.get_width() // 2, ALTURA // 2 + 10)
      )
      tela.blit(
          msg_rec, (LARGURA // 2 - msg_rec.get_width() // 2, ALTURA // 2 + 55)
      )

    pygame.display.flip()
    relogio.tick(FPS)


if __name__ == "__main__":
  main()