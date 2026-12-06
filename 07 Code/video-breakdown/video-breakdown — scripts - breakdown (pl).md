---
type: code
tags: [code, pl]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/video-breakdown/scripts/breakdown.pl"
lines: 293
---
> Код из `rstudio-skills/video-breakdown/scripts/breakdown.pl` (2026-12-06, 62ff3a5, 293 строк). Карточка: [[video-breakdown]] · Репозиторий: [[rstudio-skills]]

```perl
use strict;
use warnings;
use File::Path qw(make_path);
use File::Basename qw(basename);
use POSIX qw(floor ceil);

$ENV{MSYS2_ARG_CONV_EXCL} = '*';

my ($input, $out) = @ARGV;
die "usage: perl breakdown.pl <video> [outdir]\n" unless $input && -f $input;
my $name = basename($input);
$name =~ s/\.[^.]+$//;
$out //= "breakdown-$name";
make_path("$out/tmp");

my $FF = $ENV{FFMPEG} // 'ffmpeg';
my $FP = $ENV{FFPROBE} // 'ffprobe';
my $FONT = $ENV{BREAKDOWN_FONT} // 'C\:/Windows/Fonts/consola.ttf';
my $WIDTH = 1280;
my $THUMB = 250;

sub win { my $p = shift; $p =~ s{^/([a-zA-Z])/}{\U$1\E:/}; return $p }
sub run {
	my @cmd = @_;
	system(@cmd) == 0 or die "failed: @cmd\n";
}
sub capture {
	my @cmd = @_;
	open my $fh, '-|', @cmd or die "failed: @cmd\n";
	local $/;
	my $text = <$fh>;
	close $fh;
	return $text // '';
}
sub write_text {
	my ($path, $text) = @_;
	open my $fh, '>:encoding(UTF-8)', $path or die "$path: $!";
	print $fh $text;
	close $fh;
}
sub median {
	my @v = sort { $a <=> $b } grep { defined } @_;
	return 0 unless @v;
	return $v[int(@v / 2)];
}
sub label_filter {
	my ($textfile, $size, $color) = @_;
	return "drawtext=fontfile='$FONT':textfile='" . win($textfile) . "':fontsize=$size:fontcolor=$color:x=10:y=(h-text_h)/2";
}
sub bar {
	my ($path, $text, $height, $color) = @_;
	my $tf = "$out/tmp/" . basename($path) . ".txt";
	write_text($tf, $text);
	run($FF, '-v', 'error', '-y', '-f', 'lavfi', '-i', "color=c=0x111318:s=${WIDTH}x$height:d=1", '-vf', label_filter($tf, int($height * 0.55), $color), '-frames:v', '1', win($path));
}

my $in = win($input);

my $probe = capture($FP, '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate,avg_frame_rate:format=duration', '-of', 'default=nw=1', $in);
my %p = $probe =~ /^(\w+)=(.+)$/mg;
my $duration = $p{duration} + 0;
my ($rn, $rd) = split m{/}, $p{r_frame_rate};
my ($an, $ad) = split m{/}, $p{avg_frame_rate};
my $fileFps = $rd ? $rn / $rd : 0;
my $avgFps = $ad ? $an / $ad : $fileFps;
my $vfr = abs($fileFps - $avgFps) > 0.5 ? 'VFR' : 'CFR';

my $statsFile = "$out/tmp/stats.txt";
run($FF, '-v', 'error', '-y', '-i', $in, '-an', '-vf', "scale=320:-2,signalstats,scdet=threshold=0,metadata=print:file='" . win($statsFile) . "'", '-f', 'null', '-');
my @frames;
{
	open my $fh, '<', $statsFile or die $!;
	my $cur;
	while (my $line = <$fh>) {
		if ($line =~ /pts_time:([\d.]+)/) {
			$cur = { t => $1 + 0 };
			push @frames, $cur;
		} elsif ($cur && $line =~ /lavfi\.(?:signalstats|scd)\.(\w+)=([-\d.]+)/) {
			$cur->{$1} = $2 + 0;
		}
	}
}
die "no frames decoded\n" unless @frames;

my @kept;
{
	open my $fh, '-|', join(' ', map { qq("$_") } $FF, '-hide_banner', '-i', $in, '-an', '-vf', 'mpdecimate,showinfo', '-f', 'null', '-') . ' 2>&1' or die;
	while (<$fh>) {
		push @kept, $1 + 0 if /Parsed_showinfo.*pts_time:\s*([\d.]+)/;
	}
	close $fh;
}
@kept = (0) unless @kept;
my $realFps = @kept / ($duration || 1);

my ($hx, $hy, $hw) = (0, 0, 0);
for my $f (@frames) {
	my $w = ($f->{SATAVG} // 0);
	next unless defined $f->{HUEAVG};
	my $r = $f->{HUEAVG} * 3.14159265 / 180;
	$hx += cos($r) * $w;
	$hy += sin($r) * $w;
	$hw += $w;
}
my $hue = $hw ? (atan2($hy, $hx) * 180 / 3.14159265) : 0;
$hue += 360 if $hue < 0;
$hue = int($hue + 0.5);
my @hueNames = ([15, 'red'], [45, 'orange'], [70, 'yellow'], [160, 'green'], [200, 'cyan'], [255, 'blue'], [290, 'purple'], [335, 'pink'], [361, 'red']);
my ($hueName) = map { $_->[1] } grep { $hue < $_->[0] } @hueNames;

my @events;
my $lastBy = {};
sub add_event {
	my ($type, $t, $value, $gap) = @_;
	return if defined $lastBy->{$type} && $t - $lastBy->{$type} < $gap;
	$lastBy->{$type} = $t;
	push @events, { type => $type, t => $t, value => $value };
}
my $ydifMedian = median(map { $_->{YDIF} } @frames) || 1;
for my $i (0 .. $#frames) {
	my $f = $frames[$i];
	my @prev = map { $frames[$_]{YAVG} } grep { $_ >= 0 } ($i - 15 .. $i - 1);
	my $base = @prev ? median(@prev) : $f->{YAVG};
	my $score = $f->{score} // 0;
	my $ydif = $f->{YDIF} // 0;
	if (($f->{YAVG} // 0) - $base > 28) {
		add_event('F', $f->{t}, $f->{YAVG} - $base, 0.12);
	} elsif ($score > 12 && !(defined $lastBy->{F} && $f->{t} - $lastBy->{F} < 0.2)) {
		add_event('S', $f->{t}, $score, 0.15);
	} elsif ($ydif > 3.5 * $ydifMedian && $ydif > 6) {
		add_event('G', $f->{t}, $ydif, 0.08);
	}
}
for my $i (0 .. $#kept - 1) {
	my $gap = $kept[$i + 1] - $kept[$i];
	push @events, { type => 'H', t => $kept[$i], value => $gap } if $gap >= 0.25 && $kept[$i + 1] < $duration - 0.05;
}
@events = sort { $a->{t} <=> $b->{t} } @events;

my @windows;
for my $e (grep { $_->{type} ne 'H' } @events) {
	my ($a, $b) = (max0($e->{t} - 0.15), min($e->{t} + 0.35, $duration));
	if (@windows && $a <= $windows[-1][1] + 0.25) {
		$windows[-1][1] = $b if $b > $windows[-1][1];
		$windows[-1][2]++;
	} else {
		push @windows, [$a, $b, 1];
	}
}
sub max0 { my $v = shift; return $v < 0 ? 0 : $v }
sub min { return $_[0] < $_[1] ? $_[0] : $_[1] }
for my $w (@windows) {
	$w->[1] = $w->[0] + 1.2 if $w->[1] - $w->[0] > 1.2;
	$w->[1] = min($w->[0] + 0.3, $duration) if $w->[1] - $w->[0] < 0.3;
	my $activity = 0;
	$activity += ($_->{YDIF} // 0) for grep { $_->{t} >= $w->[0] && $_->{t} <= $w->[1] } @frames;
	$w->[3] = $activity;
}
my $maxWindows = $ENV{BREAKDOWN_WINDOWS} // 6;
@windows = (sort { $b->[3] <=> $a->[3] } @windows)[0 .. min($maxWindows, scalar @windows) - 1] if @windows;
@windows = sort { $a->[0] <=> $b->[0] } grep { defined } @windows;

sub holds_at {
	my $t = shift;
	my $idx = 0;
	for my $i (0 .. $#kept) { $idx = $i if $kept[$i] <= $t + 1e-6 }
	my $end = $idx < $#kept ? $kept[$idx + 1] : $duration;
	my $count = grep { $_->{t} >= $kept[$idx] - 1e-6 && $_->{t} < $end - 1e-6 } @frames;
	return $count;
}

my $H = 170;
my @px = ((17, 19, 24) x ($WIDTH * $H));
sub plot {
	my ($x, $y, @rgb) = @_;
	return if $x < 0 || $x >= $WIDTH || $y < 0 || $y >= $H;
	my $o = ($y * $WIDTH + $x) * 3;
	@px[$o .. $o + 2] = @rgb;
}
sub line_series {
	my ($key, $max, @rgb) = @_;
	my $prev;
	for my $f (@frames) {
		my $x = int($f->{t} / ($duration || 1) * ($WIDTH - 1));
		my $v = ($f->{$key} // 0) / $max;
		$v = 1 if $v > 1;
		my $y = int(($H - 22) - $v * ($H - 40));
		if (defined $prev) {
			my ($px0, $py0) = @$prev;
			my $steps = abs($x - $px0) > abs($y - $py0) ? abs($x - $px0) : abs($y - $py0);
			$steps ||= 1;
			for my $s (0 .. $steps) {
				plot(int($px0 + ($x - $px0) * $s / $steps), int($py0 + ($y - $py0) * $s / $steps), @rgb);
			}
		}
		$prev = [$x, $y];
	}
}
my $ydifMax = (sort { $b <=> $a } map { $_->{YDIF} // 0 } @frames)[0] || 1;
line_series('YAVG', 255, 150, 150, 150);
line_series('YHIGH', 255, 230, 200, 60);
line_series('SATAVG', 128, 90, 200, 255);
line_series('YDIF', $ydifMax, 230, 60, 60);
my %ecol = (S => [120, 140, 255], F => [255, 200, 40], G => [255, 90, 60], H => [180, 120, 255]);
for my $e (@events) {
	my $x = int($e->{t} / ($duration || 1) * ($WIDTH - 1));
	plot($x, $_, @{ $ecol{ $e->{type} } }) for 0 .. 14;
}
for my $w (@windows) {
	my $x0 = int($w->[0] / ($duration || 1) * ($WIDTH - 1));
	my $x1 = int($w->[1] / ($duration || 1) * ($WIDTH - 1));
	for my $x ($x0 .. $x1) { plot($x, $_, 40, 200, 110) for $H - 8 .. $H - 4 }
}
for my $s (0 .. floor($duration)) {
	my $x = int($s / ($duration || 1) * ($WIDTH - 1));
	plot($x, $_, 70, 72, 80) for $H - 18 .. $H - 10;
}
{
	open my $fh, '>:raw', "$out/tmp/graph.ppm" or die $!;
	print $fh "P6\n$WIDTH $H\n255\n", pack('C*', @px);
	close $fh;
}
write_text("$out/tmp/legend.txt", "luma(grey) bright(yellow) sat(blue) diff(red) | marks: S cut  F flash  G hit  H hold | green = native-fps windows");
run($FF, '-v', 'error', '-y', '-i', win("$out/tmp/graph.ppm"), '-vf', "drawtext=fontfile='$FONT':textfile='" . win("$out/tmp/legend.txt") . "':fontsize=13:fontcolor=0xb0b4c0:x=w-text_w-8:y=18", '-frames:v', '1', win("$out/tmp/graph.png"));

my $header = sprintf("%s  %.1f s  %dx%d  %.0f fps %s  %d unique (~%.1f real fps)  hue %d deg (%s)", $name, $duration, $p{width}, $p{height}, $fileFps, $vfr, scalar @kept, $realFps, $hue, $hueName // '?');
bar("$out/tmp/head.png", $header, 44, 'white');

my $drawT = "drawtext=fontfile='$FONT':text='%{eif\\:t*1000\\:d} ms':fontsize=16:fontcolor=yellow:x=6:y=6:box=1:boxcolor=black\@0.55";
my $overRows = ceil((floor($duration) + 1) / 5);
run($FF, '-v', 'error', '-y', '-i', $in, '-an', '-vf', "fps=1:start_time=0,scale=$THUMB:-2,$drawT,tile=5x$overRows:padding=6:margin=6:color=0x111318", '-frames:v', '1', win("$out/overview.jpg"));
my @holdNotes = map { my $n = holds_at($_); $n > 1 ? "$_ s x$n" : () } 0 .. floor($duration);
bar("$out/tmp/over-label.png", "1 fps overview, " . (floor($duration) + 1) . " frames" . (@holdNotes ? "  |  holds: @holdNotes" : ""), 30, '0x40d080');

my @rows;
my $wi = 0;
for my $w (@windows) {
	$wi++;
	my ($from, $to) = @$w;
	my @times = grep { $_ >= $from - 1e-6 && $_ <= $to + 1e-6 } @kept;
	my $total = grep { $_->{t} >= $from && $_->{t} <= $to } @frames;
	my $rowsAll = ceil((scalar(@times) || 1) / 5);
	run($FF, '-v', 'error', '-y', '-copyts', '-ss', sprintf('%.3f', $from), '-to', sprintf('%.3f', $to), '-i', $in, '-an', '-vf', "mpdecimate,scale=$THUMB:-2,$drawT,tile=5x$rowsAll:padding=6:margin=6:color=0x111318", '-frames:v', '1', win("$out/window-$wi.jpg"));
	my @pick;
	if (@times <= 5) {
		@pick = @times;
	} else {
		my %chosen;
		for my $e (grep { $_->{t} >= $from && $_->{t} <= $to && $_->{type} ne 'H' } @events) {
			my ($near) = sort { abs($a - $e->{t}) <=> abs($b - $e->{t}) } @times;
			$chosen{$near} = 1;
		}
		my @even = map { $times[int($_ * $#times / 4 + 0.5)] } 0 .. 4;
		for my $t (@even) {
			last if keys %chosen >= 5;
			$chosen{$t} = 1;
		}
		@pick = (sort { $a <=> $b } keys %chosen)[0 .. min(4, scalar(keys %chosen) - 1)];
	}
	my $sel = join('+', map { sprintf('lt(abs(t-%.4f)\,0.0005)', $_) } @pick) || '1';
	run($FF, '-v', 'error', '-y', '-copyts', '-ss', sprintf('%.3f', $from), '-to', sprintf('%.3f', $to + 0.02), '-i', $in, '-an', '-vf', "select='$sel',scale=$THUMB:-2,$drawT,tile=5x1:padding=6:margin=6:color=0x111318", '-frames:v', '1', win("$out/tmp/row-$wi.jpg"));
	my $types = join(' ', map { "$_->{type}\@" . int($_->{t} * 1000) } grep { $_->{t} >= $from && $_->{t} <= $to } @events);
	bar("$out/tmp/row-label-$wi.png", sprintf("Window %d  %d-%d ms native fps  %d unique of %d  %s  (all in window-%d.jpg)", $wi, $from * 1000, $to * 1000, scalar @times, $total, $types, $wi), 30, '0x40d080');
	run($FF, '-v', 'error', '-y', '-copyts', '-ss', sprintf('%.3f', $from), '-to', sprintf('%.3f', $to), '-i', $in, '-an', '-vf', 'mpdecimate,palettegen=max_colors=8:stats_mode=full:reserve_transparent=0', '-frames:v', '1', win("$out/tmp/pal-$wi.png"));
	my $raw = capture($FF, '-v', 'error', '-i', win("$out/tmp/pal-$wi.png"), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-');
	my %seen;
	my @hex = grep { !$seen{$_}++ } map { sprintf('#%02X%02X%02X', unpack('C3', substr($raw, $_ * 3, 3))) } 0 .. (length($raw) / 3) - 1;
	$w->[4] = [@hex[0 .. min(7, $#hex)]];
	$w->[5] = scalar @times;
	push @rows, ["$out/tmp/row-label-$wi.png", "$out/tmp/row-$wi.jpg"];
}

my @parts = ("$out/tmp/head.png", "$out/tmp/graph.png", "$out/tmp/over-label.png", "$out/overview.jpg", map { @$_ } @rows);
my @args = ($FF, '-v', 'error', '-y');
push @args, '-i', win($_) for @parts;
my $fc = join('', map { "[$_:v]scale=$WIDTH:-2,format=rgb24,setsar=1[v$_];" } 0 .. $#parts) . join('', map { "[v$_]" } 0 .. $#parts) . "vstack=inputs=" . scalar(@parts) . "[o]";
push @args, '-filter_complex', $fc, '-map', '[o]', '-frames:v', '1', '-q:v', '3', win("$out/sheet.jpg");
run(@args);

my $json = "{\n";
$json .= sprintf(qq(  "file": "%s",\n  "duration_ms": %d,\n  "size": "%dx%d",\n  "file_fps": %.2f,\n  "mode": "%s",\n  "unique_frames": %d,\n  "real_fps": %.1f,\n  "dominant_hue_deg": %d,\n  "dominant_hue": "%s",\n), $name, $duration * 1000, $p{width}, $p{height}, $fileFps, $vfr, scalar @kept, $realFps, $hue, $hueName // '?');
$json .= "  \"events\": [\n" . join(",\n", map { sprintf(qq(    { "type": "%s", "ms": %d, "value": %.1f }), $_->{type}, $_->{t} * 1000, $_->{value}) } @events) . "\n  ],\n";
$json .= "  \"windows\": [\n" . join(",\n", map { my $i = $_; my $w = $windows[$i]; sprintf(qq(    { "index": %d, "from_ms": %d, "to_ms": %d, "unique_frames": %d, "palette": [%s] }), $i + 1, $w->[0] * 1000, $w->[1] * 1000, $w->[5] // 0, join(', ', map { qq("$_") } @{ $w->[4] // [] })) } 0 .. $#windows) . "\n  ]\n}\n";
write_text("$out/events.json", $json);

my $md = "# Breakdown: $name\n\n$header\n\n![[sheet.jpg]]\n\n## Events\n| ms | type | value |\n|---|---|---|\n";
$md .= join('', map { sprintf("| %d | %s | %.1f |\n", $_->{t} * 1000, $_->{type}, $_->{value}) } @events);
$md .= "\nTypes: S = cut (scene change), F = flash (luma jump), G = hit (sharp frame difference), H = hold (frozen frame, value = seconds).\n\n## Windows\n";
$md .= join('', map { my $w = $windows[$_]; sprintf("- Window %d: %d-%d ms, %d unique frames, palette %s, file window-%d.jpg\n", $_ + 1, $w->[0] * 1000, $w->[1] * 1000, $w->[5] // 0, join(' ', @{ $w->[4] // [] }), $_ + 1) } 0 .. $#windows);
write_text("$out/summary.md", $md);

print "sheet: $out/sheet.jpg\nevents: $out/events.json (" . scalar(@events) . " events, " . scalar(@windows) . " windows)\n";
```
