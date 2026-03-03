# PR Context Pack (MVP)

Praktický generátor podkladů pro PR review, aby Machu nemusel ručně skládat kontext.

## Co to dělá

Vygeneruje markdown report s:
- branchem, HEAD, porovnáním vůči base branchi
- seznamem commitů pro PR
- diffstatem + top soubory podle změn
- seznamem všech změněných souborů
- risk scanem (`TODO/FIXME/HACK/XXX`) ve změněných souborech
- hotovým checklistem + skeletonem PR popisu

## Spuštění

```bash
python3 /home/tomas/.openclaw/workspace/tools/pr_context_pack.py \
  --repo /cesta/k/repu \
  --out PR_CONTEXT_PACK.md \
  --base origin/main
```

Příklad pro aktuální repo workspace:

```bash
python3 /home/tomas/.openclaw/workspace/tools/pr_context_pack.py \
  --repo /home/tomas/.openclaw/workspace \
  --out /home/tomas/.openclaw/workspace/PR_CONTEXT_PACK.md
```

## Poznámky

- Když `origin/main` neexistuje, fallbackne na `HEAD~10`.
- Výstup je čistý markdown, takže jde rovnou copy-paste do PR draftu.
