import pygame
import random
import time
import os
import sys


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
GAME_TITLE = "Meteor-Clash"
FPS = 60
HIGHSCORE_FILE = "highscore.txt"


def carregar_highscore():
    try:
        with open(HIGHSCORE_FILE, "r") as f:
            return int(f.read())
    except:
        return 0


def salvar_highscore(pontos):
    with open(HIGHSCORE_FILE, "w") as f:
        f.write(str(pontos))


class NaveEspacial(pygame.sprite.Sprite):
    def __init__(self, position=(400, 500)):
        super().__init__()
        self.original_image = pygame.image.load(
            resource_path("assets/nave_espacial.png")
        ).convert_alpha()
        self.original_image = pygame.transform.scale(self.original_image, (80, 80))
        self.image = self.original_image.copy()
        self.rect = self.image.get_rect(center=position)
        self.position = pygame.Vector2(position)
        self.speed = 5
        self.shield = 100
        self.alive = True
        self.dano_time = 0
        self.dano_duracao = 200

    def update(self, keys):
        if keys[pygame.K_LEFT]:
            self.position.x -= self.speed
        if keys[pygame.K_RIGHT]:
            self.position.x += self.speed
        if keys[pygame.K_UP]:
            self.position.y -= self.speed
        if keys[pygame.K_DOWN]:
            self.position.y += self.speed
        self.position.x = max(40, min(SCREEN_WIDTH - 40, self.position.x))
        self.position.y = max(40, min(SCREEN_HEIGHT - 40, self.position.y))
        self.rect.center = self.position
        if pygame.time.get_ticks() - self.dano_time < self.dano_duracao:
            self.image = self.original_image.copy()
            red_overlay = pygame.Surface(self.image.get_size(), pygame.SRCALPHA)
            red_overlay.fill((255, 0, 0, 120))
            self.image.blit(red_overlay, (0, 0))
        else:
            self.image = self.original_image.copy()

    def levar_dano(self, dano, all_sprites, som_explosao=None):
        self.shield -= dano
        self.dano_time = pygame.time.get_ticks()
        if self.shield <= 0 and self.alive:
            self.alive = False
            explosao = Explosao(self.rect.center)
            all_sprites.add(explosao)
            if som_explosao:
                som_explosao.play()

    def shoot(self):
        return Tiro(self.position)


class Tiro(pygame.sprite.Sprite):
    def __init__(self, position):
        super().__init__()
        self.image = pygame.Surface((5, 15))
        self.image.fill((255, 255, 0))
        self.rect = self.image.get_rect(center=position)
        self.speed = -10

    def update(self):
        self.rect.y += self.speed
        if self.rect.bottom < 0:
            self.kill()


class Asteroide(pygame.sprite.Sprite):
    def __init__(self, speed_multiplier=1.0):
        super().__init__()
        self.image_original = pygame.image.load(
            resource_path("assets/asteroide.png")
        ).convert_alpha()
        self.size_type = random.choice(["P", "M", "G"])
        size_map = {"P": 30, "M": 60, "G": 100}
        size = size_map[self.size_type]
        self.image = pygame.transform.scale(self.image_original, (size, size))
        self.rect = self.image.get_rect(
            center=(random.randint(20, SCREEN_WIDTH - 20), random.randint(-100, -40))
        )
        self.speed = pygame.Vector2(
            random.uniform(-1, 1), random.uniform(2, 6) * speed_multiplier
        )

    def update(self):
        self.rect.move_ip(self.speed)
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()


class Explosao(pygame.sprite.Sprite):
    def __init__(self, position):
        super().__init__()
        self.frames = []
        for size in range(20, 120, 20):
            frame = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.circle(frame, (255, 150, 0), (size // 2, size // 2), size // 2)
            self.frames.append(frame)
        self.index = 0
        self.image = self.frames[self.index]
        self.rect = self.image.get_rect(center=position)
        self.last_update = pygame.time.get_ticks()
        self.frame_rate = 80

    def update(self):
        now = pygame.time.get_ticks()
        if now - self.last_update > self.frame_rate:
            self.last_update = now
            self.index += 1
            if self.index >= len(self.frames):
                self.kill()
            else:
                self.image = self.frames[self.index]
                self.rect = self.image.get_rect(center=self.rect.center)


def inicializar_jogo():
    pygame.init()
    pygame.mixer.init()
    screen_info = pygame.display.Info()
    largura, altura = screen_info.current_w, screen_info.current_h
    global SCREEN_WIDTH, SCREEN_HEIGHT
    SCREEN_WIDTH, SCREEN_HEIGHT = largura, altura
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
    pygame.display.set_caption(GAME_TITLE)
    clock = pygame.time.Clock()
    bg_image_original = pygame.image.load(
        resource_path("assets/fundo_estrelado.jpg")
    ).convert()
    bg_rect = bg_image_original.get_rect()
    escala = SCREEN_HEIGHT / bg_rect.height
    nova_largura = int(bg_rect.width * escala)
    bg_image = pygame.transform.smoothscale(
        bg_image_original, (nova_largura, SCREEN_HEIGHT)
    )
    pygame.mixer.music.load(resource_path("assets/sons/musica_fundo.mp3"))
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)
    som_tiro = pygame.mixer.Sound(resource_path("assets/sons/tiro.mp3"))
    som_colisao = pygame.mixer.Sound(resource_path("assets/sons/colisao.mp3"))
    som_explosao = pygame.mixer.Sound(resource_path("assets/sons/explosao.mp3"))
    return screen, clock, bg_image, som_tiro, som_colisao, som_explosao


def desenhar_texto(screen, font, nave, score, start_time, highscore, paused):
    tempo_ativo = int(time.time() - start_time) if not paused else 0
    pontos_total = score + tempo_ativo
    texto_escudo = font.render(f"Escudo: {max(nave.shield,0)}", True, (255, 255, 255))
    texto_pontuacao = font.render(f"Pontos: {pontos_total}", True, (255, 255, 0))
    texto_recorde = font.render(f"Recorde: {highscore}", True, (0, 255, 0))
    screen.blit(texto_escudo, (10, 10))
    screen.blit(texto_pontuacao, (10, 35))
    screen.blit(texto_recorde, (10, 60))
    if paused:
        texto_pause = font.render(
            "PAUSADO - Pressione P para continuar", True, (255, 255, 255)
        )
        screen.blit(texto_pause, (SCREEN_WIDTH // 2 - 160, SCREEN_HEIGHT // 2))
    return pontos_total


def tela_game_over(screen, font, pontos, highscore):
    screen.fill((0, 0, 0))
    texto_gameover = font.render("GAME OVER", True, (255, 0, 0))
    texto_pontos = font.render(f"Pontuação final: {pontos}", True, (255, 255, 255))
    texto_recorde = font.render(f"Recorde: {highscore}", True, (0, 255, 0))
    texto_restart = font.render("Pressione ENTER para reiniciar", True, (255, 255, 0))
    screen.blit(texto_gameover, (SCREEN_WIDTH // 2 - 60, SCREEN_HEIGHT // 2 - 60))
    screen.blit(texto_pontos, (SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2 - 20))
    screen.blit(texto_recorde, (SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2 + 20))
    screen.blit(texto_restart, (SCREEN_WIDTH // 2 - 140, SCREEN_HEIGHT // 2 + 60))
    pygame.display.flip()
    esperando = True
    while esperando:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    esperando = False
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()


def tela_inicial(screen, clock, bg_image):
    titulo_font = pygame.font.SysFont("Arial", 80, bold=True)
    botao_font = pygame.font.SysFont("Arial", 50)
    COR_TEXTO = (255, 255, 255)
    COR_DESTAQUE = (255, 255, 0)
    menu_ativo = True
    while menu_ativo:
        mx, my = pygame.mouse.get_pos()
        bg_width = bg_image.get_width()
        bg_height = bg_image.get_height()
        for y in range(0, SCREEN_HEIGHT, bg_height):
            for x in range(0, SCREEN_WIDTH, bg_width):
                screen.blit(bg_image, (x, y))
        texto_titulo = titulo_font.render(GAME_TITLE, True, COR_DESTAQUE)
        rect_titulo = texto_titulo.get_rect(
            center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 4)
        )
        screen.blit(texto_titulo, rect_titulo)
        texto_iniciar = botao_font.render("Iniciar Jogo", True, COR_TEXTO)
        rect_iniciar = texto_iniciar.get_rect(
            center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
        )
        texto_sair = botao_font.render("Sair", True, COR_TEXTO)
        rect_sair = texto_sair.get_rect(
            center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 80)
        )
        if rect_iniciar.collidepoint((mx, my)):
            texto_iniciar = botao_font.render("Iniciar Jogo", True, COR_DESTAQUE)
        if rect_sair.collidepoint((mx, my)):
            texto_sair = botao_font.render("Sair", True, COR_DESTAQUE)
        screen.blit(texto_iniciar, rect_iniciar)
        screen.blit(texto_sair, rect_sair)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    if rect_iniciar.collidepoint((mx, my)):
                        return "START"
                    if rect_sair.collidepoint((mx, my)):
                        return "QUIT"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "QUIT"
        pygame.display.flip()
        clock.tick(FPS)


class Game:
    def __init__(self):
        (
            self.screen,
            self.clock,
            self.bg_image,
            self.som_tiro,
            self.som_colisao,
            self.som_explosao,
        ) = inicializar_jogo()
        self.font = pygame.font.SysFont(None, 36)
        self.highscore = carregar_highscore()
        self.paused = False
        self.reset()

    def reset(self):
        self.all_sprites = pygame.sprite.Group()
        self.tiros = pygame.sprite.Group()
        self.asteroides = pygame.sprite.Group()
        self.nave = NaveEspacial()
        self.all_sprites.add(self.nave)
        self.score = 0
        self.start_time = time.time()
        self.bg_y = 0
        self.bg_speed = 1
        self.running = True
        self.ADD_ASTEROID = pygame.USEREVENT + 1
        pygame.time.set_timer(self.ADD_ASTEROID, 1000)

    def run(self):
        while True:
            acao = tela_inicial(self.screen, self.clock, self.bg_image)
            if acao == "QUIT":
                break
            self.running = True
            while self.running:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    if event.type == pygame.KEYDOWN:
                        if (
                            event.key == pygame.K_SPACE
                            and self.nave.alive
                            and not self.paused
                        ):
                            tiro = self.nave.shoot()
                            self.all_sprites.add(tiro)
                            self.tiros.add(tiro)
                            self.som_tiro.play()
                        if event.key == pygame.K_ESCAPE:
                            self.running = False
                        if event.key == pygame.K_p:
                            self.paused = not self.paused
                            if self.paused:
                                self.pause_time = time.time()
                            else:
                                self.start_time += time.time() - self.pause_time
                    if event.type == self.ADD_ASTEROID and not self.paused:
                        tempo_jogo = int(time.time() - self.start_time)
                        dificuldade = 1 + (tempo_jogo / 60)
                        quantidade = 1 + tempo_jogo // 20
                        for _ in range(quantidade):
                            asteroide = Asteroide(dificuldade)
                            self.all_sprites.add(asteroide)
                            self.asteroides.add(asteroide)
                if not self.paused:
                    keys = pygame.key.get_pressed()
                    if self.nave.alive:
                        self.nave.update(keys)
                    for sprite in self.all_sprites:
                        if sprite is not self.nave:
                            sprite.update()
                    if self.nave.alive:
                        hits = pygame.sprite.spritecollide(
                            self.nave, self.asteroides, True
                        )
                        for _ in hits:
                            self.nave.levar_dano(
                                20, self.all_sprites, self.som_explosao
                            )
                            self.som_colisao.play()
                    hits = pygame.sprite.groupcollide(
                        self.tiros, self.asteroides, True, True
                    )
                    for asts in hits.values():
                        for ast in asts:
                            if ast.size_type == "P":
                                self.score += 30
                            elif ast.size_type == "M":
                                self.score += 20
                            else:
                                self.score += 10
                self.screen.fill((0, 0, 0))
                self.bg_y += self.bg_speed
                if self.bg_y >= SCREEN_HEIGHT:
                    self.bg_y = 0
                bg_width = self.bg_image.get_width()
                for x in range(0, SCREEN_WIDTH, bg_width):
                    self.screen.blit(self.bg_image, (x, self.bg_y))
                    self.screen.blit(self.bg_image, (x, self.bg_y - SCREEN_HEIGHT))
                self.all_sprites.draw(self.screen)
                pontos_total = desenhar_texto(
                    self.screen,
                    self.font,
                    self.nave,
                    self.score,
                    self.start_time,
                    self.highscore,
                    self.paused,
                )
                pygame.display.flip()
                self.clock.tick(FPS)
                if (
                    not self.paused
                    and not self.nave.alive
                    and not any(isinstance(s, Explosao) for s in self.all_sprites)
                ):
                    self.running = False
                    if pontos_total > self.highscore:
                        self.highscore = pontos_total
                        salvar_highscore(self.highscore)
                    tela_game_over(self.screen, self.font, pontos_total, self.highscore)
            self.reset()
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Game().run()
