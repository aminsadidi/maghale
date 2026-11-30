function W = tr_worker(id, n)
%  TR_WORKER - identity of this MATLAB process among the parallel workers (set once by tr_main, read everywhere).
if nargin == 2
    W = struct('id', id, 'n', n);  setappdata(0, 'tr_worker', W);
else
    W = getappdata(0, 'tr_worker');
    if isempty(W), W = struct('id', 1, 'n', 1); end
end
end
