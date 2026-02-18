import { redirect } from "react-router";
import prisma from "../db.server";

export const loader = async ({ params }) => {
    const { id } = params;

    const qr = await prisma.qRCode.findUnique({
        where: { id },
    });

    if (!qr) {
        throw new Response("QR Code Not Found", { status: 404 });
    }

    // Increment scans asynchronously (fire and forget sorta, but await is safer for serverless)
    await prisma.qRCode.update({
        where: { id },
        data: { scans: { increment: 1 } },
    });

    return redirect(qr.targetUrl);
};
