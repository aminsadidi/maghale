function tr_log(root, msg)
%  TR_LOG - print a time-stamped line and append it to <root>/logs/run_log.txt
s = sprintf('[%s] %s', datestr(now, 'yyyy-mm-dd HH:MM:SS'), msg);
fprintf('%s\n', s);
d = fullfile(root, 'logs');  if ~exist(d, 'dir'), mkdir(d); end
fid = fopen(fullfile(d, 'run_log.txt'), 'a');  fprintf(fid, '%s\n', s);  fclose(fid);
end
