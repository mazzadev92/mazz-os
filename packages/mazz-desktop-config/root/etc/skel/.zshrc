# MAZZ OS — Zsh configuration (Living Engineering)
HISTFILE=~/.zsh_history
HISTSIZE=10000
SAVEHIST=10000
setopt APPEND_HISTORY SHARE_HISTORY HIST_IGNORE_DUPS AUTO_CD

autoload -Uz compinit
compinit -d ~/.zcompdump 2>/dev/null || true

export EDITOR=nano
export PAGER=less
export LESS='-R'
# less termcap aux couleurs MAZZ (Champagne / Sage / Copper)
export LESS_TERMCAP_mb=$'\e[1;38;2;168;125;84m'
export LESS_TERMCAP_md=$'\e[1;38;2;201;165;122m'
export LESS_TERMCAP_me=$'\e[0m'
export LESS_TERMCAP_so=$'\e[38;2;6;9;7;48;2;201;165;122m'
export LESS_TERMCAP_se=$'\e[0m'
export LESS_TERMCAP_us=$'\e[4;38;2;148;184;154m'
export LESS_TERMCAP_ue=$'\e[0m'

command -v eza >/dev/null 2>&1 && alias ls='eza --icons=auto --group-directories-first' && alias ll='eza -la --icons=auto --group-directories-first'
command -v batcat >/dev/null 2>&1 && alias bat='batcat' && alias cat='batcat --paging=never'
command -v fdfind >/dev/null 2>&1 && alias fd='fdfind'
command -v zoxide >/dev/null 2>&1 && eval "$(zoxide init zsh)"
command -v starship >/dev/null 2>&1 && eval "$(starship init zsh)"
