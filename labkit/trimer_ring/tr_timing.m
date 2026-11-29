function out = tr_timing(root, what, faces, seconds)
%  TR_TIMING - measured cost model of one BEM solve: t = a * faces^b (fitted on this computer, stored in logs/timing.csv).
%    tr_timing(root, 'add', faces, seconds)   records a solve
%    t = tr_timing(root, 'predict', faces)    predicted seconds for one wavelength
fn = fullfile(root, 'logs', 'timing.csv');
switch what
    case 'add'
        d = fullfile(root, 'logs');  if ~exist(d, 'dir'), mkdir(d); end
        fid = fopen(fn, 'a');  fprintf(fid, '%d,%.2f\n', faces, seconds);  fclose(fid);  out = [];
    case 'predict'
        a = NaN;  b = 2.5;
        if exist(fn, 'file')
            M = dlmread(fn, ',');  M = M(M(:, 1) > 0 & M(:, 2) > 0, :);
            if size(M, 1) >= 3 && (max(M(:, 1)) / min(M(:, 1))) > 1.5
                q = polyfit(log(M(:, 1)), log(M(:, 2)), 1);  b = min(max(q(1), 1.5), 3.2);
            end
            if ~isempty(M), a = exp(median(log(M(:, 2)) - b * log(M(:, 1)))); end
        end
        if isnan(a), a = 60 / 3000 ^ b; end                       % before any measurement: 1 min for 3000 faces
        out = a * faces .^ b;
end
end
