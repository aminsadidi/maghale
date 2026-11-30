function gb = tr_freemem()
%  TR_FREEMEM - free physical memory in GB (Windows: MATLAB 'memory'; Linux: /proc/meminfo); Inf if unknown.
gb = Inf;
try
    if ispc
        [~, s] = memory;  gb = s.PhysicalMemory.Available / 2 ^ 30;
    else
        [st, out] = system('awk ''/MemAvailable/ {print $2}'' /proc/meminfo');
        if st == 0, gb = str2double(out) / 2 ^ 20; end
    end
catch
end
end
