# Par défaut, on lance juste le script (super rapide)
default:
    @test -d .venv || just install
    nix-shell --run ".venv/bin/python gemini.py"

# Commande à lancer une seule fois si tu casses tout : "just install"
install:
    nix-shell --run "uv venv && uv pip install -e ."

# Pour nettoyer
clean:
    rm -rf .venv
