import flet as ft
import random
import asyncio
import json
import os
from datetime import datetime


def main(page: ft.Page):
    page.title = "Jojo Runner"
    page.bgcolor = "#87CEEB"

    WIDTH = 1400
    HEIGHT = 700
    
    # Fichier de sauvegarde du record
    SAVE_FILE = "jojo_runner_save.json"
    
    def load_best_score():
        if os.path.exists(SAVE_FILE):
            try:
                with open(SAVE_FILE, 'r') as f:
                    data = json.load(f)
                    return data.get('best_score', 0)
            except:
                return 0
        return 0
    
    def save_best_score(score):
        data = {
            'best_score': score,
            'date': datetime.now().strftime("%Y-%m-%d %H:%M")
        }
        with open(SAVE_FILE, 'w') as f:
            json.dump(data, f)

    best_score = load_best_score()

    # ================= SPRITES ASCII ART =================
    # Personnage qui court (plusieurs frames pour animation)
    PLAYER_FRAMES = [
        "➡️🏃‍♂️",  # Course 1
        "⏩🏃",  # Course 2  
        "⬆️🤸",  # Saut
    ]
    
    COIN_EMOJI = "🪙"
    OBSTACLE_EMOJIS = ["🌵", "🪨", "🦅", "🌲"]

    # ================= MENU =================
    def launch_game():

        # ================= JOUEUR AVEC SPRITE =================
        player_sprite = ft.Text(
            PLAYER_FRAMES[0],
            size=40,
            left=100,
            top=280
        )
        player = player_sprite  # Alias for consistency
        
        # Hitbox invisible pour collisions (garde les anciennes dimensions)
        player_hitbox = ft.Container(
            width=40,
            height=50,
            left=100,
            top=300,
            visible=False  # Invisible, sert juste pour la collision
        )

        enemy = ft.Container(
            width=40,
            height=40,
            bgcolor="#E63946",
            border_radius=20,
            left=250,
            top=300
        )

        obstacles = []
        coins = []  # Nouveau: liste des pièces

        # ================= SOL INFINI =================
        ground1 = ft.Container(
            width=WIDTH,
            height=120,
            left=0,
            top=350,
            gradient=ft.LinearGradient(
                begin=ft.Alignment.TOP_CENTER,
                end=ft.Alignment.BOTTOM_CENTER,
                colors=["#8B5A2B", "#5C3A1E"]
            ),
            border=ft.border.all(2, "#3B2411"),
        )

        ground2 = ft.Container(
            width=WIDTH,
            height=120,
            left=WIDTH,
            top=350,
            gradient=ft.LinearGradient(
                begin=ft.Alignment.TOP_CENTER,
                end=ft.Alignment.BOTTOM_CENTER,
                colors=["#8B5A2B", "#5C3A1E"]
            ),
            border=ft.border.all(2, "#3B2411"),
        )

        # ================= SCORE ET HUD =================
        score = 0
        coins_collected = 0  # Nouveau: compteur de pièces
        score_text = ft.Text("Score: 0", size=20, color="white", weight="bold")
        coins_text = ft.Text("🪙: 0", size=20, color="#FFD700", weight="bold")  # Affichage pièces
        speed_text = ft.Text("Vitesse: 1.0x", size=16, color="#00FF00")  # Affichage vitesse
        info_text = ft.Text("Appuie sur ESPACE pour sauter", size=16, color="white")

        hud = ft.Container(
            width=400,
            height=90,
            left=20,
            top=20,
            border_radius=18,
            padding=15,
            bgcolor="#00000066",
            border=ft.border.all(1, "#FFFFFF33")
        )

        # ================= BACKGROUND =================
        bg1 = ft.Container(
            width=WIDTH,
            height=HEIGHT,
            left=0,
            top=0,
            gradient=ft.LinearGradient(
                begin=ft.Alignment.TOP_CENTER,
                end=ft.Alignment.BOTTOM_CENTER,
                colors=["#87CEEB", "#BDE0FE", "#E0FBFC"]
            )
        )

        bg2 = ft.Container(
            width=WIDTH,
            height=HEIGHT,
            left=WIDTH,
            top=0,
            gradient=ft.LinearGradient(
                begin=ft.Alignment.TOP_CENTER,
                end=ft.Alignment.BOTTOM_CENTER,
                colors=["#87CEEB", "#BDE0FE", "#E0FBFC"]
            )
        )

        cloud1 = ft.Container(width=140, height=60, left=300, top=120, bgcolor="white", border_radius=40)
        cloud2 = ft.Container(width=180, height=70, left=850, top=80, bgcolor="white", border_radius=40)
        cloud3 = ft.Container(width=120, height=50, left=1200, top=150, bgcolor="white", border_radius=40)

        mountain1 = ft.Container(width=400, height=220, left=500, top=150, bgcolor="#7B8CDE", opacity=0.5)
        mountain2 = ft.Container(width=500, height=260, left=1100, top=120, bgcolor="#6D7FCC", opacity=0.4)

        tree1 = ft.Container(width=25, height=90, left=420, top=260, bgcolor="#6B4F2A")
        tree2 = ft.Container(width=25, height=90, left=980, top=260, bgcolor="#6B4F2A")

        game_area = ft.Stack(width=WIDTH, height=HEIGHT)

        game_area.controls.extend([
            bg1, bg2,
            mountain1, mountain2,
            cloud1, cloud2, cloud3,
            tree1, tree2,
            ground1, ground2, 
            player_hitbox,  # Hitbox invisible
            enemy, 
            player_sprite,  # Sprite visible
            hud
        ])

        hud.content = ft.Column([
            ft.Row([score_text, coins_text], spacing=20),
            speed_text,
            info_text
        ], spacing=2)

        # ================= GAME OVER UI =================
        game_over_text = ft.Text("GAME OVER", size=50, weight="bold", color="white")
        score_final_text = ft.Text("", size=24, color="white")
        coins_final_text = ft.Text("", size=20, color="#FFD700")  # Stats pièces
        best_score_text = ft.Text("", size=18, color="white")
        restart_button = ft.ElevatedButton("REJOUER", on_click=lambda _: launch_game())
        menu_button = ft.ElevatedButton("MENU", on_click=lambda _: main_menu())
        
        game_over_container = ft.Container(
            width=450,
            height=300,
            left=int((WIDTH - 450) / 2),
            top=180,
            bgcolor="#000000CC",
            border_radius=20,
            padding=20,
            content=ft.Column(
                [game_over_text, score_final_text, coins_final_text, best_score_text, 
                 ft.Row([restart_button, menu_button], spacing=10, alignment="center")],
                alignment="center",
                horizontal_alignment="center",
                spacing=15
            )
        )

        page.controls.clear()
        page.add(game_area)
        page.update()

        # ================= PHYSIQUE =================
        player_velocity_y = 0
        gravity = 1
        is_jumping = False
        running = True

        # Vitesse de base et progression
        base_world_speed = 8
        world_speed = base_world_speed
        speed_multiplier = 1.0
        
        spawn_timer = 0
        coin_spawn_timer = 0  # Timer séparé pour les pièces
        animation_frame = 0  # Pour l'animation du sprite

        # ================= CONTRÔLES =================
        def jump(e):
            nonlocal player_velocity_y, is_jumping
            if e.key == " " and not is_jumping:  # Espace uniquement
                player_velocity_y = -15
                is_jumping = True
                player_sprite.value = PLAYER_FRAMES[2]  # Sprite saut

        def on_key(e):
            if e.key == " ":
                jump(e)
            elif e.key == "Escape":  # Pause avec Échap
                toggle_pause()

        page.on_keyboard_event = on_key

        paused = False
        
        def toggle_pause():
            nonlocal paused
            paused = not paused
            if paused:
                info_text.value = "PAUSE - Appuie sur ÉCHAP pour reprendre"
            else:
                info_text.value = "Appuie sur ESPACE pour sauter"
            page.update()

        # ================= GÉNÉRATION D'OBSTACLES =================
        def create_obstacle():
            obs_type = random.choice(OBSTACLE_EMOJIS)
            obs_height = 32
            obs_width = 32
            
            # Les oiseaux (🦅) sont en l'air, les autres au sol
            if obs_type == "🦅":
                obs_top = 250  # En l'air
            else:
                obs_top = 350 - obs_height  # Au sol

            obs = ft.Container(
                content=ft.Text(obs_type, size=20),
                width=obs_width,
                height=obs_height,
                left=WIDTH,
                top=obs_top,
                alignment=ft.Alignment.CENTER
            )

            obstacles.append(obs)
            game_area.controls.append(obs)

        # ================= GÉNÉRATION DE PIÈCES =================
        def create_coin():
            # Position aléatoire: au sol ou en l'air (entre 200 et 300)
            coin_top = random.choice([280, 220, 180])
            
            coin = ft.Container(
                content=ft.Text(COIN_EMOJI, size=20),
                width=28,
                height=28,
                left=WIDTH,
                top=coin_top,
                alignment=ft.Alignment.CENTER
            )
            
            coins.append(coin)
            game_area.controls.append(coin)

        # ================= GAME LOOP =================
        async def game_loop():
            nonlocal player_velocity_y, is_jumping, running, score, spawn_timer
            nonlocal coin_spawn_timer, animation_frame, world_speed, speed_multiplier
            nonlocal coins_collected, best_score

            while running:
                if paused:
                    await asyncio.sleep(0.1)
                    continue

                # ===== PROGRESSION DE LA DIFFICULTÉ =====
                # Augmente la vitesse progressivement
                speed_multiplier = 1.0 + (score / 2000)  # +10% tous les 200 points
                world_speed = base_world_speed * speed_multiplier
                current_enemy_speed = 5 * speed_multiplier
                
                # Met à jour l'affichage de vitesse
                speed_text.value = f"Vitesse: {speed_multiplier:.1f}x"
                
                # Change la couleur selon la vitesse
                if speed_multiplier < 1.5:
                    speed_text.color = "#00FF00"  # Vert
                elif speed_multiplier < 2.0:
                    speed_text.color = "#FFA500"  # Orange
                else:
                    speed_text.color = "#FF0000"  # Rouge (rapide!)

                score += 1
                score_text.value = f"Score: {score}"

                # Physique du joueur
                player_velocity_y += gravity
                player.top += player_velocity_y
                player_hitbox.top += player_velocity_y
                player_sprite.top += player_velocity_y

                # Animation du sprite
                animation_frame += 1
                if not is_jumping:
                    # Alterne entre les frames de course
                    if animation_frame % 10 < 5:
                        player_sprite.value = PLAYER_FRAMES[0]
                    else:
                        player_sprite.value = PLAYER_FRAMES[1]

                if player.top >= 300:
                    player.top = 300
                    player_hitbox.top = 300
                    player_sprite.top = 280
                    is_jumping = False

                # Défilement parallax
                bg1.left -= world_speed * 0.2
                bg2.left -= world_speed * 0.2

                cloud1.left -= world_speed * 0.3
                cloud2.left -= world_speed * 0.3
                cloud3.left -= world_speed * 0.3

                mountain1.left -= world_speed * 0.5
                mountain2.left -= world_speed * 0.5

                tree1.left -= world_speed
                tree2.left -= world_speed

                ground1.left -= world_speed
                ground2.left -= world_speed

                enemy.left -= current_enemy_speed

                # Déplacement des obstacles
                for obs in obstacles:
                    obs.left -= world_speed

                # Déplacement des pièces
                for coin in coins:
                    coin.left -= world_speed

                # Boucle infinie des éléments de fond
                if bg1.left <= -WIDTH:
                    bg1.left = bg2.left + WIDTH
                if bg2.left <= -WIDTH:
                    bg2.left = bg1.left + WIDTH

                if cloud1.left < -200:
                    cloud1.left = WIDTH + random.randint(100, 400)
                if cloud2.left < -200:
                    cloud2.left = WIDTH + random.randint(100, 400)
                if cloud3.left < -200:
                    cloud3.left = WIDTH + random.randint(100, 400)

                if mountain1.left < -400:
                    mountain1.left = WIDTH + random.randint(200, 600)
                if mountain2.left < -400:
                    mountain2.left = WIDTH + random.randint(200, 600)

                if tree1.left < -100:
                    tree1.left = WIDTH + random.randint(100, 400)
                if tree2.left < -100:
                    tree2.left = WIDTH + random.randint(100, 400)

                if ground1.left <= -WIDTH:
                    ground1.left = ground2.left + WIDTH
                if ground2.left <= -WIDTH:
                    ground2.left = ground1.left + WIDTH

                if enemy.left < -100:
                    enemy.left = WIDTH

                # ===== COLLISION AVEC PIÈCES =====
                for coin in coins[:]:
                    # Collision simple (distance)
                    if (abs(player_hitbox.left - coin.left) < 40 and 
                        abs(player_hitbox.top - coin.top) < 40):
                        coins_collected += 1
                        coins_text.value = f"🪙: {coins_collected}"
                        
                        # Effet visuel: faire disparaître la pièce
                        game_area.controls.remove(coin)
                        coins.remove(coin)
                        score += 50  # Bonus de points
                    
                    # Supprime si hors écran
                    elif coin.left < -50:
                        game_area.controls.remove(coin)
                        coins.remove(coin)

                # ===== COLLISION AVEC OBSTACLES =====
                for obs in obstacles[:]:
                    if obs.left < -100:
                        game_area.controls.remove(obs)
                        obstacles.remove(obs)
                        continue

                    # Détection AABB
                    if (
                        player_hitbox.left < obs.left + obs.width and
                        player_hitbox.left + player_hitbox.width > obs.left and
                        player_hitbox.top < obs.top + obs.height and
                        player_hitbox.top + player_hitbox.height > obs.top
                    ):
                        running = False
                        break

                # ===== SPAWN DES ÉLÉMENTS =====
                spawn_timer += 1
                # Fréquence augmente avec la vitesse
                spawn_threshold = max(20, int(40 / speed_multiplier))
                if spawn_timer > spawn_threshold:
                    create_obstacle()
                    spawn_timer = 0

                # Spawn des pièces (indépendant)
                coin_spawn_timer += 1
                if coin_spawn_timer > 60:  # Toutes les ~2 secondes
                    if random.random() > 0.3:  # 70% de chance
                        create_coin()
                    coin_spawn_timer = 0

                page.update()
                await asyncio.sleep(0.03)

            # ===== FIN DE PARTIE =====
            if score > best_score:
                best_score = score
                save_best_score(best_score)

            score_final_text.value = f"Score final: {score}"
            coins_final_text.value = f"Pièces collectées: {coins_collected} (+{coins_collected * 50} pts)"
            best_score_text.value = f"🏆 Meilleur: {best_score}"
            game_area.controls.append(game_over_container)
            page.on_keyboard_event = None
            page.update()

        page.run_task(game_loop)

    # ================= MENU PRINCIPAL =================
    def main_menu():
        page.controls.clear()

        title = ft.Text(
            "🏃 JOJO RUNNER 🏃",
            size=50,
            color="white",
            weight="bold"
        )
        
        # Affiche le record sauvegardé
        record_text = ft.Text(
            f"🏆 Record actuel: {best_score}", 
            size=20, 
            color="#FFD700",
            weight="bold"
        )

        page.add(
            ft.Container(
                expand=True,
                gradient=ft.LinearGradient(
                    begin=ft.Alignment.TOP_CENTER,
                    end=ft.Alignment.BOTTOM_CENTER,
                    colors=["#0F172A", "#1E3A8A", "#38BDF8"]
                ),
                content=ft.Column(
                    [
                        title,
                        record_text,
                        ft.Container(height=30),
                        ft.Text("🎮 Collecte des pièces et évite les obstacles!", size=18, color="white"),
                        ft.Text("⚡ La vitesse augmente avec le temps!", size=16, color="#00FF00"),
                        ft.Container(height=20),
                        ft.ElevatedButton(
                            "▶️  JOUER", 
                            on_click=lambda _: launch_game(),
                            style=ft.ButtonStyle(
                                color="white",
                                bgcolor="#4CAF50",
                                padding=20
                            )
                        ),
                        ft.ElevatedButton(
                            "❌  QUITTER", 
                            on_click=lambda _: page.window_close(),
                            style=ft.ButtonStyle(
                                color="white",
                                bgcolor="#F44336"
                            )
                        )
                    ],
                    alignment="center",
                    horizontal_alignment="center"
                )
            )
        )
        page.update()

    main_menu()


ft.app(target=main)