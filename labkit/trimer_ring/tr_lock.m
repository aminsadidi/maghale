function ok = tr_lock(action, lockdir)
%  TR_LOCK - cross-process lock for one (geometry, mesh, wavelength), so several MATLAB workers share the work safely.
%    ok = tr_lock('acquire', dir)   true if this process now owns the lock (mkdir is atomic on Windows and Linux)
%    tr_lock('release', dir)
%    ok = tr_lock('busy', dir)      true if another LIVE process holds it (stale locks of killed processes are removed)
%  The lock folder holds owner.txt with the process id; a lock whose process no longer runs is stale.
switch action
    case 'acquire'
        [st, ~, id] = mkdir(lockdir);
        if st && ~strcmp(id, 'MATLAB:MKDIR:DirectoryExists')
            fid = fopen(fullfile(lockdir, 'owner.txt'), 'w');  fprintf(fid, '%d\n%s\n', feature('getpid'), datestr(now, 31));  fclose(fid);
            ok = true;
        elseif stale(lockdir)
            rmdir(lockdir, 's');  ok = tr_lock('acquire', lockdir);
        else
            ok = false;
        end
    case 'release'
        if exist(lockdir, 'dir'), rmdir(lockdir, 's'); end
        ok = true;
    case 'busy'
        ok = exist(lockdir, 'dir') == 7 && ~stale(lockdir);
end
end

function s = stale(lockdir)
s = false;
f = fullfile(lockdir, 'owner.txt');
if ~exist(f, 'file')
    d = dir(lockdir);  s = ~isempty(d) && (now - d(1).datenum) > 1 / 1440;    % owner file never written (crash at creation)
    return
end
fid = fopen(f, 'r');  pid = fscanf(fid, '%d', 1);  fclose(fid);
if isempty(pid), s = true; return; end
if pid == feature('getpid'), s = true; return; end                            % our own leftover from an earlier error
d = dir(f);
if ~isempty(d) && (now - d(1).datenum) * 24 > 12
    % No single solve of this campaign takes 12 h: the owner is hung (or an old process from an earlier run).
    % End it so it frees its memory, and take the job over.
    if ispc, system(sprintf('taskkill /F /PID %d >nul 2>&1', pid)); else, system(sprintf('kill -9 %d', pid)); end
    s = true;  return
end
if ispc
    [~, out] = system(sprintf('tasklist /FI "PID eq %d" /NH', pid));  s = isempty(strfind(lower(out), 'matlab')); %#ok<STREMP>
else
    [st, ~] = system(sprintf('kill -0 %d', pid));  s = st ~= 0;
end
end
