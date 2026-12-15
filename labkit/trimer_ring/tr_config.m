function C = tr_config(mode)
%  TR_CONFIG - all parameters of the "ring trimer" campaign (edit here only).
%
%  Geometry (top view, plane z = 0, emitter at the origin):
%    dimer   : two gold rods on the x axis, tips at x = -R and x = +R (gap g = 2R).
%              The circle of radius R centred on the emitter passes through both tips (supervisor's construction).
%    R3      : third rod. Family RING: lies along a radius, its inner tip ON the circle (or rtip nm outside it),
%              at polar angle phi (90 deg = straight above the emitter).
%              Family SHIFT: R3 vertical, its tip sgap nm above the dimer surface, moved left/right by xoff.
%              Family DUAL: as RING at phi = 90, R3 length tuned to the OTHER band (pump/emission double resonance).
%              Family DOLMEN: reference, R3 parallel to the dimer (previous final design).
%  Bands: every geometry is evaluated at 1320 and 1550 nm; the arm length L of the dimer is tuned per band and gap.
if nargin < 1, mode = 'full'; end
C.mode = mode;
C.n = 1.5;                       % host refractive index
C.D = 60;                        % rod diameter (nm), all rods
C.bands = [1320 1550];           % target wavelengths (nm)
C.R = [20 25 30 40];             % circle radius = emitter-tip distance (nm), gap = 2R
C.phi = [45 52.5 60 67.5 75 82.5 90];   % RING: polar angles of R3 (deg); mirror images (180 - phi) are identical -> not computed
C.xoff = [0 15 30 60 100 150];   % SHIFT: lateral offsets of the vertical R3 (nm); -xoff is the mirror image
C.sgap = [10 20];                % SHIFT: gap between the R3 tip and the top surface of the dimer (nm)
C.rtip = [10 20 40];             % RING at 90 deg with R3 tip at R + rtip (nm)
C.dmin = 5;                      % minimal surface-to-surface distance between rods (nm); closer geometries are skipped
C.emin = 2;                      % minimal emitter-surface distance (nm)
C.hscreen = 5;                   % boundary-element size for tuning and screening (nm)
C.hfine = 4;                     % for the spectra of the best geometries (nm)
C.hcheck = 3;                    % mesh check of the very best geometry per band (nm)
C.Ltune = [-20 -10 0 10 20];     % dimer arm-length tuning offsets around the first guess (nm)
C.lamspec = 1150:25:1750;        % spectrum of the best geometries (nm)
C.pos = [0 0 0; 0 5 0; 0 10 0];  % emitter positions (all on x = 0, so mirror symmetry is exact)
C.plab = {'c', 'y5', 'y10'};
C.dirs = [1 0 0; 0 1 0; 0 0 1; 1 1 0] ./ [1; 1; 1; sqrt(2)];   % dipoles x, y, z, (x+y)/sqrt2 -> full in-plane tensor
C.dlab = {'x', 'y', 'z', 'd'};
C.topK = 6;                      % geometries with full spectra (reduced automatically if the time budget is short)
C.refine = true;                 % adaptive refinement around the best phi and xoff
C.budget_h = 144;                % total time budget (hours); the PC may run for a week
C.tau0_ns = 1.5;                 % free-space lifetime of the emitter
C.gstar_ueV = [1 10];            % pure dephasing for the indistinguishability estimate
C.gold = 'gold.dat';             % Johnson-Christy (MNPBEM table)
C.p1mesh = [4 3 2.5];            % paper-1 mesh checks (tr_paper1): meshes, single-rod wavelengths, dimer wavelengths
C.p1lam = [1250 1320 1400 1480 1550 1620 1700];  C.p1lamd = [1450 1550 1650];
switch mode
    case {'full', 'all', 'paper1', 'test', 'entangle', 'entci'}      % entangle: settings in tr_main/entangle
    case 'ci'                    % very small, coarse run that exercises every code path (GitHub test)
        C.bands = [1320 1550]; C.R = 25; C.phi = [75 90]; C.xoff = [0 30]; C.sgap = 10; C.rtip = 20; C.Ltune = [-10 10];
        C.hscreen = 14; C.hfine = 14; C.hcheck = 12; C.lamspec = [1450 1500 1550 1600 1650]; C.topK = 1; C.budget_h = 2; C.refine = true;
        C.p1mesh = [14 12 10]; C.p1lam = [1500 1550]; C.p1lamd = 1550;
    case 'quick'                 % one band, two radii: a first look in about a day
        C.bands = 1550; C.R = [20 30]; C.phi = [60 75 90]; C.xoff = [0 30 100]; C.sgap = 10; C.rtip = 20; C.topK = 3; C.budget_h = 30;
    otherwise
        error('tr_config: unknown mode %s (use all, paper1, full, quick, test, ci)', mode);
end
end
