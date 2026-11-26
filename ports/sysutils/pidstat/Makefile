PORTNAME=	pidstat
DISTVERSIONPREFIX=	v
DISTVERSION=	0.1.0
CATEGORIES=	sysutils

MAINTAINER=	brianisbornagain@gmail.com
COMMENT=	Per-process CPU and resource statistics for FreeBSD
WWW=		https://github.com/brianreborn/pidstat-freebsd

LICENSE=	BSD2CLAUSE
LICENSE_FILE=	${WRKSRC}/LICENSE

USES=		python:3.11+,run shebangfix
USE_GITHUB=	yes
GH_ACCOUNT=	brianreborn
GH_PROJECT=	pidstat-freebsd
SHEBANG_FILES=	src/pidstat

NO_ARCH=	yes
NO_BUILD=	yes

CONFLICTS_INSTALL=	p5-IPC-Locker

PLIST_FILES=	bin/pidstat \
		share/man/man1/pidstat.1.gz

do-install:
	${MKDIR} ${STAGEDIR}${PREFIX}/bin ${STAGEDIR}${PREFIX}/share/man/man1
	${INSTALL_SCRIPT} ${WRKSRC}/src/pidstat ${STAGEDIR}${PREFIX}/bin/pidstat
	${INSTALL_MAN} ${WRKSRC}/src/pidstat.1 ${STAGEDIR}${PREFIX}/share/man/man1/pidstat.1

.include <bsd.port.mk>
