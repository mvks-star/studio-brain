use strict;
use warnings;

my $FF = '/c/Users/MaxSp/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg.Essentials_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.0.2-essentials_build/bin/ffmpeg.exe';
my @bg = (93, 118, 173);
my @views = (
	['front', 'crop=282:170:0:100', 'v_front.png', 282, 170],
	['side', 'crop=245:170:280:100', 'v_side.png', 245, 170],
	['top', 'crop=300:300:723:40', 'v_top.png', 300, 300],
);

sub load {
	my ($file, $vf, $w, $h) = @_;
	my $raw = `"$FF" -v error -i "$file" -vf "$vf,scale=$w:$h" -f rawvideo -pix_fmt rgb24 -`;
	return [unpack('C*', $raw)];
}

sub mask_stats {
	my ($px, $n) = @_;
	my (@m, $cnt, @sum);
	for my $i (0 .. $n - 1) {
		my @c = @$px[$i * 3 .. $i * 3 + 2];
		my $d = 0;
		$d += ($c[$_] - $bg[$_]) ** 2 for 0 .. 2;
		$m[$i] = $d > 1600 ? 1 : 0;
		next unless $m[$i];
		$cnt++;
		$sum[$_] += $c[$_] for 0 .. 2;
	}
	return (\@m, $cnt || 0, map { $cnt ? $_ / $cnt : 0 } @sum[0 .. 2]);
}

printf "%-6s %6s %6s %6s %5s   %-13s %-13s\n", 'view', 'refpx', 'ourpx', 'area%', 'IoU', 'ref rgb', 'our rgb';
for my $v (@views) {
	my ($name, $crop, $file, $w, $h) = @$v;
	my $n = $w * $h;
	my ($rm, $rc, @rrgb) = mask_stats(load('ref.png', $crop, $w, $h), $n);
	my ($om, $oc, @orgb) = mask_stats(load($file, 'null', $w, $h), $n);
	my ($inter, $union) = (0, 0);
	for my $i (0 .. $n - 1) {
		$inter++ if $rm->[$i] && $om->[$i];
		$union++ if $rm->[$i] || $om->[$i];
	}
	printf "%-6s %6d %6d %5.0f%% %5.2f   %3d,%3d,%3d   %3d,%3d,%3d\n", $name, $rc, $oc, 100 * $oc / ($rc || 1), $inter / ($union || 1), @rrgb, @orgb;
}
