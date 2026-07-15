{ pkgs, config, ... }:
let
  MAIN_DIR = config.devenv.root;
  DJANGO_BOILERPLATE = "python3 ${MAIN_DIR}/main/manage.py";
in
{
  languages.python = {
    enable = true;
    version = "3.13";
    venv.enable = true;
    venv.requirements = ./requirements.txt;
    lsp.package = pkgs.basedpyright;
  };

  languages.javascript = {
    enable = true;
    package = pkgs.nodejs_22;
  };

  packages = with pkgs; [
    ruff
    black
    pnpm
    graphviz
  ];

  git-hooks.hooks = {
    ruff.enable = true;
    black.enable = true;
  };

  env = {
    DJANGO_SETTINGS_MODULE = "main.settings";
  };

  scripts = {
    run.exec = "${DJANGO_BOILERPLATE} runserver 0.0.0.0:8000";
    migrate.exec = "${DJANGO_BOILERPLATE} migrate";
    makemigrations.exec = "${DJANGO_BOILERPLATE} makemigrations";
    startapp.exec = " ${DJANGO_BOILERPLATE} startapp $1";
    test.exec = "pytest -v";
    lint.exec = "ruff check . && black --check .";
    lint-fix.exec = "ruff check . --fix && black .";
    shell.exec = "${DJANGO_BOILERPLATE} shell";
    seed.exec = "${DJANGO_BOILERPLATE} seed_abilities";
    init-roles.exec = "${DJANGO_BOILERPLATE} init_roles";
    arch.exec = "npx likec4 serve docs/architecture";
    arch-build.exec = "npx likec4 build -o docs/architecture/dist";
    share = {
      description = "Expose le site via tunnel SSH (URL publique, gratuit)";
      exec = ''
        PORT=8000
        echo "Connexion à serveo.net pour créer un tunnel..."
        echo "L'URL apparaîtra ci-dessous. Ctrl+C pour arrêter."
        echo ""
        ssh -o StrictHostKeyChecking=accept-new -o ServerAliveInterval=30 -R 80:localhost:''${PORT} serveo.net
      '';
    };
    find-address = {
      description = "Trouve l'adresse IP du serveur sur le réseau";
      exec = ''
        PORT=8000
        for ip in $(hostname -I); do
          if [[ ! "$ip" =~ ^(192\.168\.|10\.) ]]; then
            continue
          fi
          url="http://''${ip}:''${PORT}"
          body=$(curl --connect-timeout 3 -s "$url")
          if [[ "$body" == *"<!DOCTYPE html>"* ]] || [[ "$body" == *"<html"* ]]; then
            echo "Serveur trouvé : ''${url}"
            exit 0
          fi
        done
        echo "Aucun serveur trouvé sur le port ''${PORT}"
        exit 1
      '';
    };
    aide = {
      description = "Affiche cette aide";
      exec = ''
        echo ""
        echo "  Hubly — Commandes disponibles"
        echo "  ──────────────────────────────"
        echo ""
        echo "  run          Lance le serveur Django (0.0.0.0:8000)"
        echo "  share        Expose le site via SSH tunnel (URL publique)"
        echo "  test         Exécute les tests (pytest)"
        echo "  lint         Vérifie le formattage du code (ruff + black)"
        echo "  lint-fix     Corrige automatiquement le code"
        echo "  migrate      Applique les migrations Django"
        echo "  makemigrations  Crée les migrations Django"
        echo "  shell        Ouvre le shell Django"
        echo "  seed         Peuple la base de données (abilities)"
        echo "  init-roles   Initialise les rôles"
        echo "  arch         Ouvre l'architecture LikeC4"
        echo "  arch-build   Build l'architecture"
        echo "  find-address Trouve l'adresse IP du serveur sur le réseau"
        echo "  aide         Affiche cette aide"
        echo ""
        echo "  Lancez 'devenv up' pour démarrer le serveur + PostgreSQL"
        echo ""
      '';
    };
  };

  enterShell = ''
    echo ""
    echo "  ╭──────────────────────────────────────╮"
    echo "  │  🏗️  Hubly — Environnement prêt      │"
    echo "  ╰──────────────────────────────────────╯"
    echo ""
    echo "    Python  $(python --version)   Node  $(node --version)   PSQL  $(psql --version)"
    echo ""
    echo "    Tape 'aide' pour voir les commandes"
    echo ""
  '';
}
