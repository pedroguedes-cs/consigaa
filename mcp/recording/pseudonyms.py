"""Consistent fake values for real personal data, persisted between runs."""

from __future__ import annotations

import json
import os
import random
import re
from pathlib import Path

NAME_POOL = """
ALICE ARTUR BEATRIZ BENTO BRUNA CAIO CAMILA CARLA CECILIA CLARA DANILO DAVI
DIEGO EDUARDA ELISA ENZO FABIO FELIPE FERNANDA GABRIEL GIOVANA GUSTAVO HEITOR
HELENA IAGO ISADORA IVAN JULIA JOANA KAUAN LARA LAURA LEONARDO LIVIA LORENA
LUANA LUCAS LUIZA MARCELA MARINA MATEUS MELISSA MIGUEL NATALIA NICOLAS OTAVIO
PAULA PIETRA RAQUEL RENATO SAMUEL SOFIA TAINA TALES TIAGO VALENTINA VICENTE
VITOR YASMIN ABREU AGUIAR ALVES AMARAL ANDRADE ARAGAO ASSIS BARBOSA BARROS
BATISTA BEZERRA BRAGA BRANDAO CAMPOS CARDOSO CARVALHO CASTRO CAVALCANTI CORREIA
COSTA CUNHA DAMASCENO DIAS DUARTE FARIAS FERRAZ FIGUEIREDO FONSECA FREITAS
GALVAO GOMES GUERRA LACERDA LEMOS LOBO MACEDO MACHADO MAGALHAES MARQUES MEDEIROS
MELO MENDES MIRANDA MONTEIRO MOREIRA MOURA NASCIMENTO NEVES NOGUEIRA PACHECO
PAIVA PEIXOTO PINHEIRO PIRES PORTO QUEIROZ RAMOS REIS RIBEIRO ROCHA SALES
SAMPAIO SIQUEIRA TAVARES TEIXEIRA VASCONCELOS VIANA XAVIER
""".split()

SYLLABLES = "BA BE BI BO CA CE DA DI FA FE LA LE LI LO MA ME MI MO NA NE NI RA RE RI RO SA SE TA TE TI VA VE".split()


class Pseudonyms:
    """Maps each real value to a fake one of the same kind.

    The map is saved to a local file so the same real name gets the same fake
    name on every run. That file holds real data and must never be published.
    """

    def __init__(self, path: Path | None = None, rng: random.Random | None = None):
        self.path = path
        self.rng = rng or random.SystemRandom()
        self.maps: dict[str, dict[str, str]] = {}
        if path and path.exists():
            self.maps = json.loads(path.read_text(encoding="utf-8"))
        self.avoid: set[str] = set()

    def get(self, kind: str, real: str) -> str:
        known = self.maps.setdefault(kind, {})
        if real not in known:
            known[real] = getattr(self, f"_new_{kind}")(real, set(known.values()))
        return known[real]

    def save(self) -> None:
        if not self.path:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.maps, ensure_ascii=False, indent=1), encoding="utf-8")
        os.chmod(self.path, 0o600)

    def _new_name_token(self, real: str, used: set[str]) -> str:
        taken = used | self.avoid | {real}
        free = [n for n in NAME_POOL if n not in taken]
        if free:
            return self.rng.choice(free)
        while True:
            fake = "".join(self.rng.choice(SYLLABLES) for _ in range(3))
            if fake not in taken:
                return fake

    def _new_matricula(self, real: str, used: set[str]) -> str:
        return f"2099{len(used) + 1:07d}"

    def _new_login(self, real: str, used: set[str]) -> str:
        return f"usuario.{len(used) + 1}"

    def _new_email_local(self, real: str, used: set[str]) -> str:
        return f"pessoa{len(used) + 1}"

    def _new_id(self, real: str, used: set[str]) -> str:
        return self._random_digits(real)

    def _new_grade(self, real: str, used: set[str]) -> str:
        sep = "," if "," in real else "."
        decimals = len(real.split(sep)[1]) if sep in real else 0
        while True:
            value = self.rng.randint(0, 100) / 10
            fake = f"{value:.{decimals}f}".replace(".", sep)
            if fake != real:
                return fake

    def _new_indice(self, real: str, used: set[str]) -> str:
        return self._random_digits(real)

    def _new_code(self, real: str, used: set[str]) -> str:
        return "".join(self.rng.choice("0123456789abcdef") for _ in real)

    def _random_digits(self, real: str) -> str:
        while True:
            fake = re.sub(r"\d", lambda _: str(self.rng.randint(0, 9)), real)
            if fake != real:
                return fake
