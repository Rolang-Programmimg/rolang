-- RoLang file icon for Neovim.
--
-- LazyVim (and this setup) uses mini.icons; it also mocks nvim-web-devicons,
-- so file explorers such as neo-tree pick this icon up too.
--
-- Install: copy this file to ~/.config/nvim/lua/plugins/rolang.lua
-- (it is already installed there on this machine).
--
-- The glyph is a plain orange "R" so it renders in any font. Swap it for a
-- Nerd Font glyph of your choice if you like, e.g. a language/box-alpha icon.

return {
  {
    "nvim-mini/mini.icons",
    opts = {
      extension = {
        ro = { glyph = "R", hl = "MiniIconsOrange" },
        rolang = { glyph = "R", hl = "MiniIconsOrange" },
        rol = { glyph = "R", hl = "MiniIconsOrange" },
      },
      filetype = {
        rolang = { glyph = "R", hl = "MiniIconsOrange" },
      },
    },
  },
}
