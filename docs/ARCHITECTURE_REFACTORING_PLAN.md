# Plano de Refatoração Arquitetural — Asteroids-X

## Status
- **Tipo:** planejamento (sem implementação)
- **Data:** 2026-12-23
- **Escopo:** reorganização arquitetural incremental do projeto Asteroids-X (Python + Pygame + SQLite)
- **Restrição desta etapa:** nenhum código de runtime foi alterado; apenas este documento foi criado.

## 1. Diagnóstico arquitetural

### 1.1 Visão geral atual

O projeto é um jogo 2D funcional, com estrutura pequena e flat no pacote `classPack/`. O ponto de entrada é `main.py`, que instancia `Game` e chama `run()`.

Estrutura real observada:

```text
Asteroids-X/
├── Assets/                  # sprites e sons (caminhos sensíveis)
├── classPack/               # todo o código da aplicação/jogo
│   ├── Asteroid.py
│   ├── Background.py
│   ├── Bullet.py
│   ├── Const.py
│   ├── DBProxy.py
│   ├── Entity.py
│   ├── EntityFactory.py
│   ├── EntityMediator.py
│   ├── Game.py
│   ├── Level.py
│   ├── Menu.py
│   ├── Player.py
│   └── Score.py
├── DBScore.db               # banco SQLite existente na raiz
├── main.py
├── setup.py                 # empacotamento cx_Freeze (inclui classPack e Assets)
├── requirements.txt
├── requirements-dev.txt
└── mypy.ini
```

Observações relevantes do estado atual:
- Não existe pasta `docs/` nem testes automatizados.
- Há artefatos `__pycache__` versionados/localmente presentes no workspace.
- `Assets/sondes/` é o nome real da pasta de áudio (grafia incomum, mas usada pelo código).
- `setup.py` empacota `classPack` e `Assets` e usa `main.py` como script principal.
- O banco `DBScore.db` já existe na raiz e contém dados reais.

### 1.2 Responsabilidades por arquivo (estado atual)

| Arquivo | Responsabilidade real | Observações |
|---|---|---|
| `main.py` | Bootstrap da aplicação | Apenas cria `Game` e executa. |
| `classPack/Game.py` | Loop principal de navegação | Coordena menu, níveis e score; conhece opções de menu por string. |
| `classPack/Menu.py` | Tela de menu | Renderiza, lê input, toca música, anima background, retorna opção. |
| `classPack/Level.py` | Loop da partida (god object) | Input indireto, spawn, update, draw, HUD, música, timer, eventos, score, transição. |
| `classPack/Score.py` | Tela de score + persistência | Captura nome, calcula score por modo, salva no SQLite, exibe TOP 10, toca música. |
| `classPack/Entity.py` | Base abstrata de entidade | Carrega imagem do disco com Pygame, cria máscara/rect, define `move()`. |
| `classPack/Player.py` | Entidade jogador | Movimento, rotação, aceleração, leitura de teclado, disparo, desenho. |
| `classPack/Asteroid.py` | Entidade asteroide | Carregamento de sprite aleatório, vida/dano/score, movimento linear. |
| `classPack/Bullet.py` | Entidade projétil | Movimento linear, desenho rotacionado. |
| `classPack/Background.py` | Entidade de fundo | Movimento/parallax simples com wrap. |
| `classPack/EntityFactory.py` | Criação de entidades | Cria player, asteroides e backgrounds; contém lógica de spawn/direção. |
| `classPack/EntityMediator.py` | Regras de colisão/saúde/score | Colisão, wrap, remoção, dano, split de asteroides, atribuição de score. |
| `classPack/DBProxy.py` | Acesso SQLite | Cria tabela, insere score, consulta TOP 10, fecha conexão. |
| `classPack/Const.py` | Constantes globais | Config, cores, teclas, eventos, velocidades, dano, layout de score, volume. |

### 1.3 Problemas e acoplamentos identificados

#### Responsabilidades misturadas
- `Level` concentra orquestração de partida, loop, input de disparo (via entidade), spawn, regras de fim, HUD, áudio, eventos Pygame e mutação de `player_score`.
- `Player` mistura modelo de domínio (estado/velocidade/ângulo/vida/score) com input físico (`pygame.key.get_pressed()`), mapeamento de teclas (`Const`) e criação de `Bullet`.
- `Score` mistura UI, fluxo de tela, validação de nome, regra de cálculo de score por modo, formatação de data, música e persistência SQL.
- `Menu` mistura UI, input, áudio e composição de entidades de fundo.
- `EntityMediator` mistura colisão, regras de dano, limpeza de entidades, progressão por split de asteroides e pontuação.
- `EntityFactory` mistura factory, regra de spawn aleatório, direção inicial e composição de background por nível.

#### Acoplamento com Pygame
- Quase todos os módulos importam Pygame diretamente.
- Domínio/entidades dependem de `pygame.Surface`, `pygame.Rect`, `pygame.Vector2`, `pygame.mask`, `pygame.image.load`, `pygame.transform`.
- Input é lido no domínio (`Player.move`/`shoot`) e também nas telas (`Menu`, `Score`, `Level` para QUIT).
- `Const.py` depende de constantes de tecla/evento do Pygame.

#### Acoplamento com SQLite/persistência
- `Score` instancia `DBProxy` diretamente com caminho hardcoded `./DBScore.db`.
- `DBProxy` cria schema no construtor e expõe consulta SQL sem interface de repositório.
- A UI conhece o formato de persistência (`name`, `score`, `date`) e a consulta TOP 10.

#### Acoplamentos e problemas técnicos concretos
- **Caminhos relativos hardcoded:** `Assets/...` e `./DBScore.db` dependem do working directory.
- **Tipagem/frágil em factory:** `EntityFactory.get_entity` retorna tipos heterogêneos (`Player | Asteroid | list[Background] | None` implícito), exigindo `isinstance` em vários pontos.
- **Mutação de lista durante iteração:** `EntityMediator.verify_colision` remove entidades de `entity_list` enquanto itera; isso pode pular elementos (risco de regressão se alterado sem cuidado).
- **Ordenação de score potencialmente incorreta:** `score` é salvo como `TEXT` no schema e consultado com `ORDER BY score DESC` (ordenação lexicográfica). O código atual passa `score` numérico ao salvar, mas a coluna permanece texto; dados legados podem ordenar errado.
- **Comportamento de fim de jogo:** `Game.run()` chama `score.save()` após o fluxo de níveis mesmo quando `level_return` final é `False` (game over). A tela sempre mostra "YOU WIN!!" — comportamento atual preservado conscientemente, mas deve ser documentado.
- **Uso de APIs Pygame antigas/typos de nomenclatura:** `pygame.font.SysFont`, nomes como `verify_colision`, `wrep_position`, `conection`, `Spauneds` (não funcionais, mas aumentam custo de manutenção).
- **`Entity.__init__` exige posição/size de forma rígida e acopla carregamento de asset ao construtor.**
- **`Asteroid` lê diretório de assets no construtor para escolher sprite aleatório (I/O em criação de entidade).**
- **`Const.py` concentra domínios diferentes:** input, gameplay, UI, áudio, layout, eventos.
- **Sem testes automatizados:** qualquer refatoração depende de smoke tests manuais.

### 1.4 Oportunidades de reutilização

- Reaproveitar as entidades existentes (`Player`, `Asteroid`, `Bullet`, `Background`) como núcleo do domínio.
- Reaproveitar `EntityFactory` como base de uma factory de gameplay, separando spawn policy.
- Reaproveitar a lógica de `EntityMediator` ao separá-la em sistemas (`collision`, `health/damage`, `scoring`, `wrap/bounds`).
- Reaproveitar as telas `Menu` e `Score` como base para `presentation/screens`, extraindo apenas persistência e regras.
- Reaproveitar `DBProxy` como semente de `ScoreRepository` + `connection/schema`.
- Reaproveitar constantes, mas separadas por contexto (settings de jogo, bindings, UI, assets).

### 1.5 Riscos de regressão (principais)

- **Controles 1P/2P alterados por engano** (mapeamento atual: P1 WASD+SPACE, P2 setas+RETURN).
- **Mudança na física/feel** (aceleração, rotação, desaceleração, velocidade máxima, wrap).
- **Spawn/split de asteroides** (quantidade, direção ±45°, tamanhos, limites por nível).
- **Pontuação incorreta** (quem recebe score, média cooperativo, máximo competitivo, empate).
- **Quebra de ranking** por migração de tipo `score` TEXT/INTEGER.
- **Assets não encontrados** ao mudar working directory/empacotamento.
- **Quebra do empacotamento cx_Freeze** por mover `classPack`/`main.py` sem ajustar `setup.py`.
- **Mudança de timing** por alterar `pygame.time.set_timer`/clock.
- **Bugs "fantasmas"** ao corrigir mutação de lista durante iteração sem teste de colisão.
## 2. Arquitetura proposta

### 2.1 Princípios de desenho adotados

- **SRP:** cada módulo terá uma razão principal de mudança (regra de jogo, input, render, persistência, coordenação).
- **Baixo acoplamento:** domínio não importa tela nem SQLite; telas não executam SQL; input não move entidade diretamente por acesso global.
- **Alta coesão:** código de colisão junto de colisão; código de score junto de score.
- **DIP pragmático:** `application` depende de contratos simples (protocolos/interfaces) para repositório/clock/random/provider quando trouxer benefício de teste.
- **OCP seletivo:** extensibilidade onde já existe variação real (modos de jogo, sistemas de regras, telas), sem criar abstrações genéricas desnecessárias.
- **Migração gradual:** manter compatibilidade por adaptadores/shims (`main.py`, aliases de import, paths) durante a transição.

### 2.2 Estrutura alvo (referência ajustada ao código real)

```text
Asteroids-X/
├── Assets/
├── docs/
│   └── ARCHITECTURE_REFACTORING_PLAN.md
├── src/
│   └── asteroids/
│       ├── __init__.py
│       ├── game/
│       │   ├── __init__.py
│       │   ├── entities/
│       │   │   ├── __init__.py
│       │   │   ├── entity.py
│       │   │   ├── player.py
│       │   │   ├── asteroid.py
│       │   │   ├── bullet.py
│       │   │   └── background.py
│       │   ├── systems/
│       │   │   ├── __init__.py
│       │   │   ├── collision_system.py
│       │   │   ├── movement_system.py
│       │   │   └── scoring_system.py
│       │   ├── game_state.py
│       │   └── level.py
│       ├── input/
│       │   ├── __init__.py
│       │   ├── controls.py
│       │   ├── keyboard.py
│       │   └── input_handler.py
│       ├── application/
│       │   ├── __init__.py
│       │   ├── game_controller.py
│       │   └── score_service.py
│       ├── presentation/
│       │   ├── __init__.py
│       │   ├── renderer.py
│       │   ├── screens/
│       │   │   ├── __init__.py
│       │   │   ├── menu_screen.py
│       │   │   ├── game_screen.py
│       │   │   └── score_screen.py
│       │   └── components/
│       │       ├── __init__.py
│       │       ├── hud.py
│       │       └── text.py
│       ├── infrastructure/
│       │   ├── __init__.py
│       │   └── database/
│       │       ├── __init__.py
│       │       ├── connection.py
│       │       ├── score_repository.py
│       │       └── schema.sql
│       └── config/
│           ├── __init__.py
│           └── settings.py
├── tests/
│   ├── test_player.py
│   ├── test_collision.py
│   ├── test_scoring.py
│   └── test_score_repository.py
├── main.py
├── setup.py
├── requirements.txt
├── README.md
└── .gitignore
```

### 2.3 Ajustes recomendados à estrutura solicitada (pragmáticos)

Esses ajustes mantêm a intenção da proposta, mas evitam abstrações desnecessárias:

1. **`game/world.py` (opcional, fase posterior)**: extrair a composição de `entity_list`/spawn policy do `Level` se `level.py` ficar sobrecarregado. Não criar antes da necessidade real.
2. **`game/spawn.py` ou manter `EntityFactory` renomeada**: a criação/spawn aleatório de asteroides é regra de jogo relevante; pode virar `game/spawn_factory.py` ou ser incorporada em `level/world`. Evitar duas factories sem papel claro.
3. **`presentation/assets.py` (opcional)**: centralizar carregamento/cache de imagens/sons para tirar I/O dos construtores de entidades. Útil para testabilidade, mas só se implementado de forma simples.
4. **`config/paths.py` ou helpers em `settings.py`**: necessário para resolver `Assets/` e `DBScore.db` de forma compatível com execução local e cx_Freeze.
5. **`tests/conftest.py` (opcional)**: útil para fixtures pygame headless/SQLite temporário.
6. **Compatibilidade de entrada:** manter `main.py` na raiz como entrypoint. Ele pode passar a chamar `asteroids.application.game_controller` (ou wrapper equivalente) após migração.

Não criar: `services/`, `utils/`, `managers/` genéricos, eventos complexos, ECS completo, ou camada de abstração para cada função Pygame.

### 2.4 Responsabilidade dos módulos alvo

| Módulo | Responsabilidade | Não deve fazer |
|---|---|---|
| `game/entities/*` | Estado e comportamento local das entidades (posição, vida, ângulo, cooldown, dados de dano/score) | Ler teclado, SQL, navegar telas, tocar música. |
| `game/systems/movement_system.py` | Atualizar movimento de entidades a partir de estado/comandos/dt-regras existentes | Renderizar, carregar assets, persistir. |
| `game/systems/collision_system.py` | Detectar colisões, aplicar dano, marcar remoções/eventos de impacto | Desenhar HUD, consultar banco, ler teclado. |
| `game/systems/scoring_system.py` | Regras de pontuação por evento (asteroide destruído, bônus futuro) | SQL, render, input. |
| `game/game_state.py` | Estado da partida (entidades, nível, timeout, status, score por jogador, modo) | Loop pygame, SQL. |
| `game/level.py` | Regras de progressão/spawn do nível (timeout, limite de asteroides, próximo nível) | Renderização direta, acesso SQLite. |
| `input/controls.py` | Contrato de comandos (`PlayerControls`) | Ler `pygame.event`/teclado. |
| `input/keyboard.py` | Mapear teclas físicas para comandos por jogador | Mover entidades, aplicar regras de jogo. |
| `input/input_handler.py` | Coletar input do frame e produzir comandos para o jogo | Renderizar, persistir, aplicar dano. |
| `application/game_controller.py` | Orquestrar app: janela, clock, telas, transições, injeção de dependências | Implementar colisão/movimento/SQL detalhado. |
| `application/score_service.py` | Caso de uso de score: calcular nome/score por modo, salvar, obter TOP 10 | Desenhar tela, executar SQL bruto. |
| `presentation/renderer.py` | Desenhar estado/tela usando Pygame | Regras de jogo, SQL. |
| `presentation/screens/*` | Fluxo de UI de cada tela (menu, jogo, score) | Regras de colisão/dano/persistência direta. |
| `presentation/components/*` | HUD/texto reutilizável | Estado global do jogo, SQL. |
| `infrastructure/database/connection.py` | Abrir conexão SQLite, configurar caminho, aplicar schema/migração segura | Regras de score da UI. |
| `infrastructure/database/score_repository.py` | `save()`/`get_top10()` e mapeamento de registros | Renderizar, ler teclado. |
| `config/settings.py` | Constantes/configurações (janela, gameplay, bindings, assets, DB) | Lógica de runtime. |

### 2.5 Contrato de input (alvo)

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class PlayerControls:
    rotate_left: bool = False
    rotate_right: bool = False
    accelerate: bool = False
    reverse: bool = False
    shoot: bool = False
```

Diretrizes:
- `keyboard.py` lê `pygame.key.get_pressed()` (ou eventos, se necessário) e devolve `PlayerControls`.
- `input_handler.py` entrega comandos por jogador (`dict[player_id, PlayerControls]`).
- `Player`/sistemas recebem `PlayerControls` no update; nenhuma entidade chama `pygame.key.get_pressed()`.
- Os bindings atuais devem ser preservados via `settings.py`:
  - Player1: `W/A/S/D` + `SPACE`
  - Player2: `UP/LEFT/DOWN/RIGHT` + `RETURN`

### 2.6 Fronteira com Pygame (decisão pragmática)

Para preservar comportamento e evitar reescrita, **não** será feita abstração total de Pygame na primeira refatoração.

**Aceitável no domínio (fase inicial):**
- `pygame.Vector2` como valor matemático.
- `Rect`/`mask` para colisão e posicionamento (já intrínsecos ao comportamento atual).
- Constantes/tipos necessários para compatibilidade.

**Deve sair do domínio:**
- `pygame.key.get_pressed()`, `pygame.event.get()`, `pygame.QUIT/KEYDOWN`.
- `pygame.display.flip()`, `pygame.mixer_music`, `window.blit()`.
- `pygame.image.load()` dentro de entidades (migrar para provider de assets/renderer ou injeção simples).
- `sys.exit()` / `pygame.quit()` espalhados (centralizar no controller).

**Meta incremental:** primeiro isolar input/render/persistência; depois reduzir I/O de asset no construtor de entidades.
## 3. Mapeamento de migração

| Arquivo atual | Novo destino | Responsabilidade atual | Responsabilidade futura | Alterações necessárias | Dependências afetadas |
|---|---|---|---|---|---|
| `main.py` | `main.py` (mantido) + bootstrap para `src/asteroids/application/game_controller.py` | Inicia `Game` | Entrypoint compatível | Trocar import para novo controller/app; manter execução `python main.py` | `setup.py`, imports de pacote, working dir |
| `classPack/Game.py` | `src/asteroids/application/game_controller.py` | Loop principal, navegação menu/nível/score | Orquestração da aplicação e transição de telas | Extrair criação de janela/clock/deps; delegar fluxo para telas/serviços; remover regra de score por string | `Menu`, `Level`, `Score`, `Const` |
| `classPack/Menu.py` | `src/asteroids/presentation/screens/menu_screen.py` | Menu + input + render + música | Tela de menu | Receber renderer/input/assets; retornar ação/enum; remover SQL/quit global | `EntityFactory`, `Const`, Pygame |
| `classPack/Level.py` | `src/asteroids/presentation/screens/game_screen.py` + `src/asteroids/game/level.py` + `src/asteroids/game/game_state.py` | Loop da partida completo | Tela de jogo (apresentação) + estado/regras de nível (domínio) | Separar update/draw/input; mover timeout/spawn/estado para `game`; HUD para componente | `Player`, `Bullet`, `EntityMediator`, `EntityFactory`, `Const` |
| `classPack/Score.py` | `src/asteroids/presentation/screens/score_screen.py` + `src/asteroids/application/score_service.py` | Tela score + cálculo + SQL + música | Tela de entrada/exibição + caso de uso | Extrair persistência para service/repository; extrair cálculo de score por modo; receber dados via DTO | `DBProxy`, `Const`, `EntityFactory` |
| `classPack/Entity.py` | `src/asteroids/game/entities/entity.py` | Base de entidade + carregamento de imagem | Base de entidade/domínio visual mínimo | Remover I/O direto quando possível; receber sprite/surface/provider; manter rect/mask/posição | Pygame, assets |
| `classPack/Player.py` | `src/asteroids/game/entities/player.py` | Movimento, input, tiro, desenho | Estado/comportamento do jogador orientado a comandos | Trocar `pygame.key.get_pressed()` por `PlayerControls`; separar draw para renderer; manter física | `Bullet`, `Const`, Pygame |
| `classPack/Asteroid.py` | `src/asteroids/game/entities/asteroid.py` | Asteroide + escolha de sprite + movimento | Entidade asteroide | Injetar escolha de sprite/size metadata; manter vida/dano/score/direção | `Const`, filesystem, Pygame |
| `classPack/Bullet.py` | `src/asteroids/game/entities/bullet.py` | Projétil + movimento + desenho | Entidade projétil | Manter movimento; draw opcionalmente delegado ao renderer | `Const`, Pygame |
| `classPack/Background.py` | `src/asteroids/game/entities/background.py` | Fundo + movimento | Entidade fundo | Manter wrap; parametrizar tamanho/tela por settings | `Const`, Pygame |
| `classPack/EntityFactory.py` | `src/asteroids/game/level.py` (spawn helpers) ou `src/asteroids/game/spawn_factory.py` | Factory + spawn + composição de backgrounds | Criação/spawn de entidades de jogo | Separar construção de entidades de política de spawn; remover retorno heterogêneo ambíguo | `Player`, `Asteroid`, `Background`, `Const` |
| `classPack/EntityMediator.py` | `src/asteroids/game/systems/collision_system.py`, `movement_system.py`, `scoring_system.py` | Colisão, wrap, dano, split, score, cleanup | Sistemas de regras | Quebrar métodos estáticos em funções/sistemas testáveis; corrigir mutação durante iteração com cuidado; preservar regras | entidades, factory/spawn |
| `classPack/DBProxy.py` | `src/asteroids/infrastructure/database/connection.py` + `score_repository.py` + `schema.sql` | Conexão + schema + CRUD + consulta | Infra de persistência isolada | Separar conexão/schema; criar `save/get_top10`; migrar `score` para INTEGER com compatibilidade | SQLite, `Score`/service |
| `classPack/Const.py` | `src/asteroids/config/settings.py` (+ enums/dataclasses simples se necessário) | Constantes globais mistas | Configurações centralizadas por domínio | Dividir seções (window, colors, gameplay, bindings, assets, db); manter valores padrão | todos os módulos |
| (novo) | `src/asteroids/input/controls.py` | inexistente | Contrato de comando | Criar `PlayerControls` | Player, keyboard, testes |
| (novo) | `src/asteroids/input/keyboard.py` | inexistente | Leitura de teclado Pygame | Encapsular `pygame.key.get_pressed()` e bindings | controller/game screen |
| (novo) | `src/asteroids/input/input_handler.py` | inexistente | Agregação de comandos do frame | Produzir comandos P1/P2 | game screen/controller |
| (novo) | `src/asteroids/application/score_service.py` | inexistente | Caso de uso de score | Orquestrar cálculo + repositório | score screen, repository |
| (novo) | `src/asteroids/presentation/renderer.py` | inexistente | Renderização central | Centralizar draw de entidades/HUD/background | screens, entidades |
| (novo) | `src/asteroids/presentation/components/hud.py` | inexistente | HUD | Extrair textos de vida/score/timeout/fps | game screen |
| (novo) | `src/asteroids/presentation/components/text.py` | inexistente | Render de texto | Reuso de fonte/surface/rect | menu/score/hud |
| (novo) | `src/asteroids/infrastructure/database/schema.sql` | inexistente | Schema explícito | Formalizar tabela e migração | connection/repository |
| `setup.py` | `setup.py` (atualizado na fase de empacotamento) | Build cx_Freeze | Build compatível com nova estrutura | Ajustar `include_files`/packages para `src` ou manter shim; validar assets/DB | distribuição Windows |
| `DBScore.db` | `DBScore.db` (mantido na raiz, caminho configurável) | Persistência real | Persistência preservada | Não mover por padrão; suportar caminho legado | connection/repository |

## 4. Diagrama de dependências

```mermaid
flowchart LR
    subgraph Presentation[Presentation]
        MenuScreen[menu_screen]
        GameScreen[game_screen]
        ScoreScreen[score_screen]
        Renderer[renderer]
        HUD[components/hud]
        Text[components/text]
    end

    subgraph Input[Input]
        InputHandler[input_handler]
        Keyboard[keyboard]
        Controls[controls]
    end

    subgraph Application[Application]
        GameController[game_controller]
        ScoreService[score_service]
    end

    subgraph Game[Game / Domínio]
        GameState[game_state]
        Level[level]
        Movement[movement_system]
        Collision[collision_system]
        Scoring[scoring_system]
        Entities[entities/*]
    end

    subgraph Infrastructure[Infrastructure]
        Repo[score_repository]
        Conn[connection]
        Schema[schema.sql]
    end

    subgraph Config[Config]
        Settings[settings]
    end

    GameController --> MenuScreen
    GameController --> GameScreen
    GameController --> ScoreScreen
    GameController --> InputHandler
    GameController --> ScoreService
    GameController --> Settings

    MenuScreen --> Renderer
    GameScreen --> Renderer
    GameScreen --> HUD
    ScoreScreen --> Text
    HUD --> Text
    Renderer --> Entities

    InputHandler --> Keyboard
    InputHandler --> Controls
    Keyboard --> Settings

    GameScreen --> InputHandler
    GameScreen --> GameState
    GameScreen --> Level

    Level --> Entities
    Level --> Movement
    Level --> Collision
    Level --> Scoring
    Level --> Settings

    Movement --> Entities
    Movement --> Controls
    Collision --> Entities
    Scoring --> Entities
    GameState --> Entities

    ScoreService --> Repo
    Repo --> Conn
    Conn --> Schema
    Conn --> Settings

    %% Dependências a eliminar
    Entities -.X leitura direta de teclado .-> Keyboard
    Entities -.X SQL/render global .-> Repo
    ScoreScreen -.X SQL direto .-> Conn
    MenuScreen -.X pygame.quit/sys.exit .-> GameController
```

**Dependências permitidas:** Presentation/Input/Application -> Game (estado/contratos); Application -> Infrastructure (via serviço/repositório); todos podem ler `config.settings`.

**Dependências a eliminar:** `game/entities` -> `pygame.key.get_pressed()`/SQLite/telas; `presentation` -> SQL; regras de jogo em telas; `sys.exit()` espalhado.

## 5. Fluxos de execução

### 5.1 Entrada do jogador até atualização da lógica

```mermaid
sequenceDiagram
    participant Pygame as Pygame Event/Key
    participant Controller as GameController/GameScreen
    participant Input as InputHandler/Keyboard
    participant Controls as PlayerControls
    participant Level as Level/GameState
    participant Player as Player/MovementSystem

    Pygame->>Controller: eventos do frame + pressed keys
    Controller->>Input: collect(frame)
    Input->>Controls: monta PlayerControls por jogador
    Input-->>Controller: comandos P1/P2
    Controller->>Level: update(commands, dt/tick)
    Level->>Player: apply controls (rotate/accelerate/shoot)
    Player-->>Level: estado atualizado / pedido de disparo
    Level->>Level: cria Bullet no GameState (se cooldown permitir)
```

Estado atual equivalente: `Level.run()` chama `ent.move()`/`ent.shoot()` e `Player` lê `pygame.key.get_pressed()` internamente.

### 5.2 Atualização do jogo até renderização

```mermaid
sequenceDiagram
    participant Controller as GameController
    participant Screen as GameScreen
    participant State as GameState/Level
    participant Systems as Movement/Collision/Scoring
    participant Renderer as Renderer/HUD
    participant Window as Pygame Window

    Controller->>Screen: frame tick
    Screen->>State: update()
    State->>Systems: mover entidades
    State->>Systems: verificar colisões/wrap/bounds
    Systems-->>State: dano, remoções, splits, score
    State->>Systems: aplicar saúde/remoções/spawn resultante
    Screen->>Renderer: render(state)
    Renderer->>Window: draw background/entities/bullets
    Renderer->>HUD: draw hud(score/health/timeout/fps)
    HUD->>Window: blit textos
    Screen->>Window: flip()
```

Estado atual equivalente: `Level.run()` mistura update, draw, HUD e `pygame.display.flip()` no mesmo método.

### 5.3 Finalização da partida até armazenamento da pontuação no SQLite

```mermaid
sequenceDiagram
    participant Screen as GameScreen
    participant Controller as GameController
    participant ScoreScreen as ScoreScreen
    participant Service as ScoreService
    participant Repo as ScoreRepository
    participant DB as SQLite

    Screen-->>Controller: resultado da partida (modo, scores P1/P2, motivo)
    Controller->>ScoreScreen: open(resultado)
    ScoreScreen->>Service: calculate_score(mode, p1, p2)
    ScoreScreen->>ScoreScreen: captura nome (input)
    ScoreScreen->>Service: save_score(name, score, date)
    Service->>Repo: save(name, score, date)
    Repo->>DB: INSERT INTO scores/dados(...)
    ScoreScreen->>Service: get_top10()
    Service->>Repo: get_top10()
    Repo->>DB: SELECT ... ORDER BY score DESC LIMIT 10
    DB-->>ScoreScreen: ranking
```

Estado atual equivalente: `Score.save()` calcula, lê nome, chama `DBProxy.save()` e depois `show()`/consulta TOP 10.
## 6. Plano de implementação incremental

### Fase 0 — Baseline e segurança de refatoração
**Objetivo:** estabelecer base de comparação antes de mover código.
- **Arquivos:** `docs/` (este plano), futuro `tests/` (na implementação), nenhum código de runtime.
- **Ações:** registrar smoke test manual; capturar comportamento atual (menus, 1P/2P, split, score, TOP 10, game over); mapear comandos de execução.
- **Dependências:** nenhuma.
- **Riscos:** baixo; risco principal é não registrar comportamento já estranho (ex.: "YOU WIN!!" no game over).
- **Critério de conclusão:** checklist de smoke test documentado e reproduzível.
- **Testes:** execução manual `python main.py`; validação de abertura de menu, partida, ranking e fechamento.

### Fase 1 — Introduzir pacote `src/asteroids` e compatibilidade de bootstrap
**Objetivo:** criar esqueleto da nova arquitetura sem mudar comportamento.
- **Arquivos:** `main.py`, `setup.py` (planejado), `src/asteroids/__init__.py`, `config/settings.py`.
- **Ações:** mover constantes de `Const.py` para `settings.py` por domínio; manter `Const.py` como shim temporário ou migrar imports gradualmente; garantir resolução de paths (`Assets`, `DBScore.db`).
- **Dependências:** Fase 0.
- **Riscos:** quebra de import/empacotamento; assets não encontrados por path relativo.
- **Critério de conclusão:** jogo inicia por `main.py` com mesma aparência/comportamento.
- **Testes:** smoke test de inicialização/menu; build local cx_Freeze (quando aplicável).

### Fase 2 — Isolar input (sem mudar física)
**Objetivo:** remover leitura de teclado das entidades.
- **Arquivos:** `classPack/Player.py` -> `game/entities/player.py`; novos `input/controls.py`, `keyboard.py`, `input_handler.py`; `Level`/`game_screen`.
- **Ações:** criar `PlayerControls`; alterar `Player.move/shoot` para receber comandos/estado de tiro; mover mapeamento de teclas para `keyboard.py`/`settings.py`; adaptar loop de nível.
- **Dependências:** Fase 1.
- **Riscos:** inverter controles, quebrar disparo contínuo/cooldown, alterar sensibilidade.
- **Critério de conclusão:** P1 e P2 jogam com os mesmos controles e cadência de tiro.
- **Testes:** unitário de mapeamento teclado->comandos; unitário de `Player` com comandos; smoke 1P/2P.

### Fase 3 — Separar estado e regras de nível
**Objetivo:** tirar regra de jogo do loop de render.
- **Arquivos:** `Level.py`, `EntityFactory.py`, `EntityMediator.py`, novos `game_state.py`, `game/level.py`, `systems/*`.
- **Ações:** criar `GameState`; mover spawn timeout/limite para `level.py`; mover colisão/wrap/split/score para sistemas; manter `EntityMediator` como fachada temporária se útil.
- **Dependências:** Fase 2.
- **Riscos:** regressão em colisões por mutação de lista; asteroides não splitam; score atribuído ao jogador errado.
- **Critério de conclusão:** regras de jogo passam em testes unitários e smoke test de partida.
- **Testes:** `test_collision.py`, `test_scoring.py`, testes de split/spawn; smoke de Level1->Level2.

### Fase 4 — Isolar renderização e telas
**Objetivo:** fazer UI apenas apresentar estado.
- **Arquivos:** `Menu.py`, `Score.py`, `Level.py`, novos `renderer.py`, `screens/*`, `components/*`.
- **Ações:** extrair `text/hud`; mover desenho de entidades para renderer; telas recebem estado/ações; centralizar `QUIT`/fechamento no controller.
- **Dependências:** Fases 1-3.
- **Riscos:** regressão visual, HUD incorreto, FPS/texto/posições mudadas.
- **Critério de conclusão:** telas renderizam igual (ou equivalente aceitável) e sem SQL/regras de domínio.
- **Testes:** smoke visual manual; teste unitário para formatação de HUD/score (onde puro).

### Fase 5 — Isolar persistência SQLite
**Objetivo:** remover SQL da UI e tornar score testável.
- **Arquivos:** `DBProxy.py`, `Score.py`, novos `connection.py`, `score_repository.py`, `schema.sql`, `score_service.py`.
- **Ações:** criar repositório com `save()` e `get_top10()`; mover caminho DB para settings; tratar migração de `score` TEXT->INTEGER com compatibilidade; UI chama serviço.
- **Dependências:** Fase 1 (paths), Fase 4 (tela de score desacoplada).
- **Riscos:** perda/ordenação incorreta de dados legados; lock de arquivo; caminho errado do DB.
- **Critério de conclusão:** ranking preserva dados existentes e ordena numericamente.
- **Testes:** integração SQLite com DB temporário + fixture simulando schema legado TEXT.

### Fase 6 — Limpeza, compatibilidade e empacotamento
**Objetivo:** remover shims desnecessários e consolidar.
- **Arquivos:** `setup.py`, `main.py`, imports antigos `classPack/*`, README (somente se necessário e aprovado).
- **Ações:** decidir manter ou aposentar `classPack` como shim fino; atualizar `setup.py`; remover duplicações; alinhar mypy/ruff.
- **Dependências:** Fases 2-5 estáveis.
- **Riscos:** quebrar execução antiga; build cx_Freeze incompleto.
- **Critério de conclusão:** `python main.py` funciona; build empacota assets e jogo abre.
- **Testes:** smoke final completo; build/package smoke.

### Ordem recomendada de execução
`Fase 0 -> Fase 1 -> Fase 2 -> Fase 3 -> Fase 4 -> Fase 5 -> Fase 6`.

Fase 5 pode começar após Fase 1 em paralelo técnico, mas é mais segura após Fase 4 para evitar retrabalho na tela de score.
## 7. Estratégia de testes

### 7.1 Nível unitário (domínio/sistemas)
Prioridade alta, sem janela real:
- `test_player.py`
  - rotação esquerda/direita altera ângulo.
  - aceleração/frenagem respeita velocidade máxima/mínima.
  - desaceleração gradual quando sem input.
  - disparo respeita cooldown e gera projétil com direção/ângulo corretos.
- `test_collision.py`
  - colisão bullet x asteroid aplica dano e marca remoção.
  - colisão player x asteroid aplica dano.
  - wrap de player/asteroid nas bordas.
  - bullet fora da tela é removida.
  - split de asteroide grande->2 médios e médio->2 pequenos (direções ±45°).
- `test_scoring.py`
  - destruição por bullet do Player1 soma score no Player1.
  - modo cooperativo: média de P1/P2.
  - modo competitivo: maior score; empate tratado conforme regra definida (preservar comportamento atual ou corrigir com aprovação).

Técnica: usar objetos reais simples com Rect/mask fake ou superfícies pequenas em modo headless (`SDL_VIDEODRIVER=dummy`) quando necessário.

### 7.2 Nível integração (SQLite)
- `test_score_repository.py`
  - cria DB temporário.
  - `save()` persiste registro.
  - `get_top10()` retorna no máximo 10 em ordem decrescente numérica.
  - compatibilidade com schema legado (`score TEXT`) e dados existentes.
  - datas/nomes preservados.

### 7.3 Regressão de fluxos (smoke/manual e automatizável depois)
- **Fluxo menu:** iniciar jogo, navegar opções, entrar em cada modo, abrir score, sair.
- **Fluxo 1P:** mover, atirar, destruir asteroide, pontuar, passar Level1->Level2, finalizar.
- **Fluxo 2P cooperativo:** dois jogadores simultâneos, score médio salvo.
- **Fluxo 2P competitivo:** vencedor recebe nome/score conforme regra.
- **Fluxo game over:** perder vida, confirmar comportamento de tela final (preservado ou ajustado).
- **Fluxo ranking:** salvar score e confirmar TOP 10.

### 7.4 Critérios mínimos por fase
- Fases 2-3: testes unitários verdes para input/movimento/colisão/score.
- Fase 5: teste de integração SQLite verde.
- Fase 6: smoke manual completo + build.

## 8. Compatibilidade e migração

### 8.1 Banco SQLite existente
- **Preservar `DBScore.db` na raiz por padrão.**
- `connection.py` deve aceitar caminho configurável (default: raiz do projeto/working dir legado).
- `schema.sql` deve criar tabela se não existir (`CREATE TABLE IF NOT EXISTS`).
- Migração de tipo:
  - detectar schema legado `dados(score TEXT)`.
  - criar tabela nova `scores` ou migrar `dados` com `score INTEGER`.
  - copiar dados com `CAST(score AS INTEGER)` e fallback seguro para valores inválidos.
  - executar em transação; manter backup lógico/estratégia de rollback (cópia do arquivo antes da migração em implementação real).
- `get_top10()` deve ordenar por valor numérico (`CAST(score AS INTEGER)` durante transição ou coluna INTEGER após migração).

### 8.2 Dados de pontuação
- Preservar `name`, `score`, `date` existentes.
- Manter limite TOP 10.
- Não apagar registros.

### 8.3 Caminhos de assets
- Centralizar base path em `settings.py` (ex.: resolver relativo ao projeto/`sys._MEIPASS` quando empacotado).
- Preservar estrutura `Assets/...` e nomes de arquivos, incluindo `Assets/sondes/`.
- Evitar hardcode espalhado de `"Assets"`.

### 8.4 Controles
- Preservar exatamente:
  - P1: W/A/S/D, tiro SPACE.
  - P2: setas, tiro RETURN.
- Preservar `ESC` na tela de score para voltar.

### 8.5 Inicialização e execução
- Manter `python main.py` funcionando.
- Manter `pygame` como runtime.
- `setup.py` deve continuar empacotando assets e código executável (ajuste na fase 6).
- Avaliar inclusão do `DBScore.db` apenas se desejado pelo produto; por padrão não sobrescrever banco de usuário.

### 8.6 Migração gradual de código
- Permitir shims temporários (`classPack.Const` importando de `settings`, etc.) para reduzir risco.
- Remover shims apenas após validação.

## 9. Critérios de aceite

A refatoração será considerada concluída quando:

1. **Arquitetura**
   - Código de jogo, input, apresentação e persistência estiver separado conforme responsabilidades definidas.
   - Nenhuma entidade de domínio lê teclado diretamente.
   - Nenhuma tela executa SQL diretamente.

2. **Funcionalidade preservada**
   - Menu abre e navega corretamente.
   - Modos 1P, 2P cooperativo e 2P competitivo funcionam.
   - Movimento, tiro, colisão, dano, wrap e split de asteroides funcionam como antes.
   - Progressão Level1 -> Level2 funciona.
   - Pontuação e TOP 10 funcionam.

3. **Persistência**
   - `DBScore.db` legado é lido sem perda de dados.
   - Novos scores são salvos corretamente.
   - Ranking ordena numericamente.

4. **Compatibilidade**
   - `python main.py` inicia o jogo.
   - Assets carregam com a estrutura atual.
   - Controles P1/P2 permanecem iguais.

5. **Qualidade**
   - Testes unitários para player/colisão/score passando.
   - Teste de integração para repositório SQLite passando.
   - Smoke test manual dos fluxos principais registrado.

6. **Empacotamento (quando fase 6 executada)**
   - Build cx_Freeze inclui código e `Assets` e inicia o jogo.

## 10. Decisões técnicas que precisam de aprovação antes da implementação

1. **Comportamento "YOU WIN!!" no game over:** hoje `Game.run()` chama `score.save()` mesmo após derrota. Preservar esse comportamento ou corrigir para exibir "GAME OVER" e só salvar quando apropriado?
2. **Migração do DB:** manter tabela `dados` por compatibilidade ou criar `scores` e migrar dados? (recomendação: compatibilizar leitura/escrita com `dados` e migrar tipo de `score` com segurança).
3. **Nível de desacoplamento do Pygame:** aceitar `pygame.Vector2/Rect/mask` no domínio na primeira etapa (recomendado) ou exigir abstrações completas desde já?
4. **Pacote `classPack`:** manter como shim temporário para compatibilidade ou remover após migração completa?
5. **Correção de bugs colaterais durante refatoração:** exemplos: ordenação TEXT de score, mutação de lista durante iteração, `pygame.quit/sys.exit` espalhados. Recomendação: corrigir com testes, desde que não altere gameplay.
6. **Local do banco em build distribuído:** manter `DBScore.db` ao lado do executável/working dir atual ou mover para diretório de usuário (mudança de comportamento).

## 11. Fora de escopo (nesta refatoração)

- Reescrita para ECS.
- Troca de Pygame por outra engine/framework.
- Novas mecânicas, menus, modos ou efeitos.
- Mudança de assets/áudio.
- Balanceamento de gameplay.
- CI/CD, exceto ajustes mínimos necessários aos testes locais (se aprovados na implementação).
