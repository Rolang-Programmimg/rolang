-- RoLang LSP (Neovim 0.11+ native config: auto-loaded from lsp/ on the
-- runtimepath and enabled for filetypes matched here).
-- Install: copy to ~/.config/nvim/lsp/rolang.lua (already there on the
-- dev machine). Requires `rolang` on PATH.
return {
  cmd = { "rolang", "lsp" },
  filetypes = { "rolang" },
  root_markers = { "rolang.toml", ".git" },
}
