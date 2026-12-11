-- RoLang helpers for Neovim: :RoRun, :RoCompile, :RoCheck (JSON diagnostics), :RoFmt, :RoDebug
-- Enable the bundled LSP config (lsp/rolang.lua) explicitly: some
-- distributions (LazyVim) do not auto-enable non-lspconfig servers.
if vim.lsp and vim.lsp.enable then
  pcall(vim.lsp.enable, "rolang")
end
-- Install: copy this file to ~/.config/nvim/plugin/rolang.lua
-- (it is already installed there on this machine).

local function ro_file(opts)
  if opts and opts.args and opts.args ~= "" then
    return opts.args
  end
  local f = vim.fn.expand("%:p")
  if f == "" then
    vim.notify("RoLang: open a .ro file first, or pass one: :RoRun file.ro", vim.log.levels.ERROR)
    return nil
  end
  return f
end

vim.api.nvim_create_user_command("RoRun", function(opts)
  local file = ro_file(opts)
  if not file then
    return
  end
  vim.cmd("botright split | resize 12 | terminal rolang run " .. vim.fn.shellescape(file))
end, { nargs = "?", desc = "Run the current RoLang (.ro) file with `rolang run`" })

vim.api.nvim_create_user_command("RoCompile", function(opts)
  local file = ro_file(opts)
  if not file then
    return
  end
  local out = vim.fn.expand("%:p:r") .. ".bin"
  vim.cmd("botright split | resize 12 | terminal rolang compile "
          .. vim.fn.shellescape(file) .. " -o " .. vim.fn.shellescape(out))
end, { nargs = "?", desc = "Compile the current RoLang (.ro) file to a native binary (same name + .bin)" })

vim.api.nvim_create_user_command("RoCheck", function(opts)
  local file = ro_file(opts)
  if not file then
    return
  end
  -- 0.9+: machine-readable diagnostics; jump to the error location.
  local out = vim.fn.system({ "rolang", "check", file, "--json" })
  local ok, diag = pcall(vim.json.decode, out)
  if ok and diag.ok then
    vim.notify(out, vim.log.levels.INFO)
    return
  end
  if ok and diag.file then
    local msg = diag.message or "check failed"
    if diag.suggestion then
      msg = msg .. " (did you mean '" .. diag.suggestion .. "'?)"
    end
    vim.notify(msg, vim.log.levels.ERROR)
    if diag.line and diag.line > 0 then
      vim.api.nvim_win_set_cursor(0, { diag.line, math.max((diag.column or 1) - 1, 0) })
    end
    return
  end
  -- Fallback (older rolang without --json): plain text output.
  if vim.v.shell_error == 0 then
    vim.notify(out, vim.log.levels.INFO)
  else
    vim.notify(out, vim.log.levels.ERROR)
  end
end, { nargs = "?", desc = "Check the current RoLang (.ro) file with `rolang check --json` (jumps to errors)" })

vim.api.nvim_create_user_command("RoFmt", function(opts)
  local file = ro_file(opts)
  if not file then
    return
  end
  vim.cmd.write()
  local out = vim.fn.system({ "rolang", "fmt", file })
  if vim.v.shell_error ~= 0 then
    vim.notify("RoLang fmt failed: " .. out, vim.log.levels.ERROR)
    return
  end
  -- Reload the formatted buffer from disk.
  vim.cmd("edit!")
  vim.notify("RoLang fmt: " .. file, vim.log.levels.INFO)
end, { nargs = "?", desc = "Format the current RoLang file with `rolang fmt` (reloads buffer)" })

vim.api.nvim_create_user_command("RoDebug", function(opts)
  local file = ro_file(opts)
  if not file then
    return
  end
  vim.cmd("botright split | resize 20 | terminal rolang debug " .. vim.fn.shellescape(file))
end, { nargs = "?", desc = "Debug the current RoLang file (`rolang debug`, RoStudio debugger protocol)" })
