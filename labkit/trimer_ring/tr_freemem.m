function [gb, tot] = tr_freemem()
%  TR_FREEMEM - free and total physical memory in GB (Windows: MATLAB 'memory'; Linux: /proc/meminfo); Inf if unknown.
gb = Inf;  tot = Inf;
try
    if ispc
        [~, s] = memory;  gb = s.PhysicalMemory.Available / 2 ^ 30;  tot = s.PhysicalMemory.Total / 2 ^ 30;
    else
        [st, out] = system('awk ''/MemAvailable/ {print $2}'' /proc/meminfo');
        if st == 0, gb = str2double(out) / 2 ^ 20; end
        [st, out] = system('awk ''/MemTotal/ {print $2}'' /proc/meminfo');
        if st == 0, tot = str2double(out) / 2 ^ 20; end
    end
catch
end
end
