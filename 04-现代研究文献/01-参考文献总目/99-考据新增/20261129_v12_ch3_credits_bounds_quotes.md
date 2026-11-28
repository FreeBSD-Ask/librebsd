# TUHS 2BSD 档案（ref10699／ref11353 复用）与 McKusick 追述（ref3778 复用）本批引文卡——2BSD 贡献者语境与 PDP-11 边界域

- **性质 A**：TUHS utree 2BSD 源码树页（ref10699 复用，网页存档 L3）——后世归档述介
- **性质 B**：2.11BSD 35th Anniversary Edition PL500 readme（ref11353 复用，TUHS Archive 直取 2026-11-29，快照 `script/_v12_b078_pl500.txt`）——补丁序列档案说明（网页存档 L3）
- **性质 C**：McKusick《Twenty Years of Berkeley Unix》（ref3778 复用，当事人追述 L4，D1 块锚 block:493429＝块 55）
- **quote A（PL500 readme 首行与补丁定义行；逐字）**：⇥2.11BSD 35th Anniversary Edition PL500 (November 2026) … 500:␣␣the patchkit that will convert a Patch #499 system to PL500.（行首制表符与双空格照录；quotecheck 空白归一命中）
- **quote B（块 55 地址空间硬约束段；逐字）**：While both Karels and I believed that it would be impossible to get a system that compiled to 250 Kbytes on the VAX to fit in the 64-Kbyte address space of the PDP-11, we agreed that Bostic could finish up his attempts to do so. Much to our amazement, the port was done successfully, using an intricate set of overlays and auxiliary processor states found on the PDP-11.
- **quote C（块 55 节奏段，中段省略号跳过；逐字）**：In October 1986, Keith Bostic joined the CSRG. One condition of his employment was that he be allowed to finish up a project that he had been working on at his previous job, which was to port 4.3BSD to the PDP-11. … The result was the 2.11BSD release, done by Casey Leedom and Bostic, which is still in use on some of the last remaining PDP-11's still in production in 1998.
- **考据注**：A＝TUHS 述介以捐赠载体（spencer_2bsd.tar.gz）与编目时戳指认（3.9.6，绑定 CL-RM-496047）；B＝补丁序列贡献痕迹限于序号推进与物项清单、全件无个人署名（3.9.5，新 claim）；C＝250KB／64KB 硬约束量化与 overlay 移植（3.10.1，新 claim）、1986-10 入职条件→2.11BSD 完成的节奏链（3.10.5，新 claim）。3.9.3 落 CL-2-009（curses 论文致谢，库存链首宿落块，evidence block:449459 早存）；3.10.4 绑 CL-RM-499506（b076 4.2.4 动因 claim 第 2 宿主）。quotecheck 3/3 逐字命中（空白归一）。
- **本批落点**：V12.3.9.3／V12.3.9.5／V12.3.9.6／V12.3.10.1／V12.3.10.4／V12.3.10.5 六题（6 块＝3 新 claim＋3 绑定；DOC_MINE）
- **考据日期**：2026-11-29（supp-V12-b078；归档述介／L3，当事人追述／L4）
