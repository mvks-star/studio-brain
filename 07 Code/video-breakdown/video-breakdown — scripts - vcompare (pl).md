---
type: code
tags: [code, pl]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/video-breakdown/scripts/vcompare.pl"
lines: 101
---
> Код из `rstudio-skills/video-breakdown/scripts/vcompare.pl` (2026-12-06, 62ff3a5, 101 строк). Карточка: [[video-breakdown]] · Репозиторий: [[rstudio-skills]]

```perl
use strict;
use warnings;

my $FF = $ENV{FFMPEG} || 'ffmpeg';
my ($video, $out, $refdir, $list) = @ARGV;
die "usage: vcompare.pl <video> <outdir> <refdir> [ms,ms,...]
" unless $refdir;
my @times = split /,/, ($list || '433,566,666,800,1100,1500,2000');
my ($W, $H) = (178, 107);
mkdir $out;

sub run { system(@_) == 0 or die "failed: @_\n" }

run($FF, '-v', 'error', '-y', '-i', $video, '-vf', "signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=$out/y.txt", '-f', 'null', '-');
my (@seg, $t, $on);
open my $fh, '<', "$out/y.txt" or die;
while (<$fh>) {
	$t = $1 if /pts_time:([\d.]+)/;
	next unless /YAVG=([\d.]+)/;
	my $lit = $1 >= 60 ? 1 : 0;
	if ($lit && !$on) { push @seg, [$t, $t] }
	$seg[-1][1] = $t if $lit;
	$on = $lit;
}
close $fh;
my $want = @times + 1;
@seg = @seg[-($want + 1) .. -1] if @seg > $want + 1;
my $bg = @seg == $want + 1 ? shift @seg : undef;
die "expected $want or " . ($want + 1) . " lit segments, got " . scalar(@seg) . "\n" unless @seg == $want;
my $live = pop @seg;

my $crop = 'crop=ih*712/428:ih,scale=712:428';
sub grab {
	my ($at, $file) = @_;
	run($FF, '-v', 'error', '-y', '-ss', sprintf('%.3f', $at), '-i', $video, '-frames:v', '1', '-vf', $crop, $file);
}
grab($bg ? ($bg->[0] + $bg->[1]) / 2 : $live->[0] + 0.02, "$out/bg.png");
for my $i (0 .. $#times) {
	grab(($seg[$i][0] + $seg[$i][1]) / 2, "$out/ours_$times[$i].png");
	grab($live->[0] + $times[$i] / 1000, "$out/live_$times[$i].png");
}

sub pixels {
	my ($file) = @_;
	my $raw = `"$FF" -v error -i "$file" -vf scale=$W:$H -f rawvideo -pix_fmt rgb24 -`;
	return [unpack('C*', $raw)];
}

sub stats {
	my ($img, $base) = @_;
	my ($n, $add, $cov, $sx, $sy, $sxx, $syy, $r, $g, $bl, $peak) = (0) x 11;
	for my $p (0 .. $W * $H - 1) {
		my @c = @$img[$p * 3 .. $p * 3 + 2];
		my @o = @$base[$p * 3 .. $p * 3 + 2];
		my $y = 0.299 * $c[0] + 0.587 * $c[1] + 0.114 * $c[2];
		my $d = $y - (0.299 * $o[0] + 0.587 * $o[1] + 0.114 * $o[2]);
		$add += $d if $d > 0;
		next unless $d > 25;
		my ($x, $yy) = ($p % $W / $W, int($p / $W) / $H);
		$cov++; $sx += $x; $sy += $yy; $sxx += $x * $x; $syy += $yy * $yy;
		$r += $c[0]; $g += $c[1]; $bl += $c[2];
		$peak = $y if $y > $peak;
	}
	my $N = $W * $H;
	return sprintf('%5.1f %5.1f    -      -     -     -       -        -', $add / $N, 100 * $cov / $N) unless $cov;
	my ($mx, $my) = ($sx / $cov, $sy / $cov);
	my ($R, $G, $B) = map { $_ / $cov } ($r, $g, $bl);
	my ($max, $min) = ((sort { $b <=> $a } $R, $G, $B)[0], (sort { $a <=> $b } $R, $G, $B)[0]);
	my $sat = $max ? ($max - $min) / $max : 0;
	return sprintf('%5.1f %5.1f %5.0f%% %5.0f%% %5.0f%% %5.0f%%  %3d,%3d,%3d  %4.2f',
		$add / $N, 100 * $cov / $N, 100 * $mx, 100 * $my,
		100 * sqrt(abs($sxx / $cov - $mx * $mx)), 100 * sqrt(abs($syy / $cov - $my * $my)), $R, $G, $B, $sat);
}

my $refbg = pixels("$refdir/bg.png");
my $ourbg = pixels("$out/bg.png");
open my $rep, '>', "$out/metrics.txt" or die;
printf $rep "%-5s %-4s %5s %5s %6s %6s %6s %6s  %-11s %4s\n", 'ms', 'src', 'light', 'cover', 'cx', 'cy', 'sx', 'sy', 'rgb', 'sat';
for my $ms (@times) {
	printf $rep "%-5s %-4s %s\n", $ms, 'ref', stats(pixels("$refdir/$ms.png"), $refbg);
	printf $rep "%-5s %-4s %s\n", $ms, 'ours', stats(pixels("$out/ours_$ms.png"), $ourbg);
	printf $rep "%-5s %-4s %s\n", $ms, 'live', stats(pixels("$out/live_$ms.png"), $ourbg);
}
close $rep;

my (@in, @lay);
my ($cw, $ch) = (356, 214);
for my $i (0 .. $#times) {
	push @in, '-i', "$refdir/$times[$i].png", '-i', "$out/ours_$times[$i].png";
	my ($col, $row) = (($i % 2) * 2, int($i / 2));
	push @lay, ($col * $cw) . '_' . ($row * $ch), (($col + 1) * $cw) . '_' . ($row * $ch);
}
my $k = 2 * @times;
my $f = join('', map { "[$_:v]scale=$cw:$ch\[s$_];" } 0 .. $k - 1)
	. join('', map { "[s$_]" } 0 .. $k - 1)
	. "xstack=inputs=$k:layout=" . join('|', @lay) . ":fill=black";
run($FF, '-v', 'error', '-y', @in, '-filter_complex', $f, "$out/sheet.jpg");
printf "segments: bg=%s stills=%d live=%.2f-%.2f\n", $bg ? 'yes' : 'no', scalar(@seg), @$live;
print "sheet: $out/sheet.jpg\n";
open $rep, '<', "$out/metrics.txt"; print while <$rep>;
```
