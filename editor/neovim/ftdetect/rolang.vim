" RoLang filetype detection (.ro files)
augroup RoLangFtdetect
  autocmd!
  autocmd BufNewFile,BufRead *.ro setfiletype rolang
  autocmd BufNewFile,BufRead *.rolang setfiletype rolang
  autocmd BufNewFile,BufRead *.rol setfiletype rolang
augroup END
