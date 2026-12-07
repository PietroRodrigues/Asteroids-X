### 🚀 Asteroid X

Asteroid X é um jogo 2D desenvolvido em Python com Pygame, inspirado em jogos clássicos de arcade, como Asteroids. Controle uma nave espacial, destrua asteroides que se dividem em fragmentos menores e tente sobreviver pelo maior tempo possível enquanto acumula pontos.

### 🎮 Objetivo

- Destruir os asteroides.
- Sobreviver sem colidir.
- Alcançar a maior pontuação possível e entrar no TOP 10.

### 🛠️ Tecnologias utilizadas

- Python 3.x
- Pygame
- SQLite (classificação de pontuações)
- Krita (edição de sprites)

### 📷 Capturas de tela do jogo

**Menu**

![Imagem](https://github.com/user-attachments/assets/f6da0133-8778-4cdb-aabc-9c3e849c1de9)

**Jogabilidade**

![Imagem](https://github.com/user-attachments/assets/63460369-1675-431e-81ab-74e902b8beef)

### 🧠 Lógica do jogo

- A nave gira com as teclas de direção e se movimenta na direção para a qual está apontada.
- Os disparos são realizados na direção atual da nave.
- Asteroides grandes se dividem em dois asteroides médios quando destruídos.
- Asteroides médios se dividem em dois asteroides pequenos.
- As colisões utilizam detecção precisa por máscara de pixels.
- As pontuações são salvas automaticamente em um banco de dados SQLite.

### 👤 Autor

Criado por Pietro Rodrigues.

Sinta-se à vontade para contribuir, aprimorar ou adaptar este projeto.
