import { useLoaderData, useFetcher } from "react-router";
import {
    Page,
    Layout,
    Card,
    Button,
    TextField,
    BlockStack,
    Text,
    List,
    InlineStack,
    Box,
} from "@shopify/polaris";
import { authenticate } from "../shopify.server";
import prisma from "../db.server";
import { useState } from "react";
import { QRCodeCanvas } from "qrcode.react";

export const loader = async ({ request }) => {
    const { session } = await authenticate.admin(request);
    const qrcodes = await prisma.qRCode.findMany({
        where: { shop: session.shop },
        orderBy: { createdAt: "desc" },
    });
    return { qrcodes, shop: session.shop };
};

export const action = async ({ request }) => {
    const { session } = await authenticate.admin(request);
    const formData = await request.formData();
    const title = formData.get("title");
    const targetUrl = formData.get("targetUrl");

    if (!title || !targetUrl) return { error: "Missing fields" };

    await prisma.qRCode.create({
        data: {
            shop: session.shop,
            title: String(title),
            targetUrl: String(targetUrl),
        },
    });

    return { success: true };
};

export default function QRPage() {
    const { qrcodes, shop } = useLoaderData();
    const fetcher = useFetcher();
    const [title, setTitle] = useState("");
    const [url, setUrl] = useState("");

    const appUrl = (typeof window !== "undefined" && window.location.origin) || "";

    return (
        <Page title="ForeverQR Manager">
            <Layout>
                <Layout.Section>
                    <Card>
                        <BlockStack gap="500">
                            <Text as="h2" variant="headingMd">Create New QR Link</Text>
                            <fetcher.Form method="post">
                                <BlockStack gap="400">
                                    <TextField
                                        label="Title"
                                        name="title"
                                        value={title}
                                        onChange={setTitle}
                                        autoComplete="off"
                                        placeholder="e.g. Summer Promo Box"
                                    />
                                    <TextField
                                        label="Destination URL"
                                        name="targetUrl"
                                        value={url}
                                        onChange={setUrl}
                                        autoComplete="off"
                                        placeholder="https://google.com"
                                    />
                                    <Button submit variant="primary" loading={fetcher.state === "submitting"}>
                                        Create QR Code
                                    </Button>
                                </BlockStack>
                            </fetcher.Form>
                        </BlockStack>
                    </Card>
                </Layout.Section>

                <Layout.Section>
                    <Card>
                        <BlockStack gap="200">
                            <Text as="h2" variant="headingMd">Your Active Codes</Text>
                            {qrcodes.length === 0 ? (
                                <Text>No QR codes yet. Create one above!</Text>
                            ) : (
                                qrcodes.map((qr) => (
                                    <Box key={qr.id} padding="400" borderColor="border" borderWidth="025" borderRadius="200">
                                        <InlineStack align="space-between" blockAlign="center">
                                            <BlockStack>
                                                <Text variant="headingSm" as="h3">{qr.title}</Text>
                                                <Text tone="subdued">{qr.targetUrl}</Text>
                                                <Text tone="success">Scans: {qr.scans}</Text>
                                                <Text tone="critical">Link: {appUrl}/q/{qr.id}</Text>
                                            </BlockStack>
                                            <div style={{ background: 'white', padding: '10px' }}>
                                                <QRCodeCanvas value={`${appUrl}/q/${qr.id}`} size={64} />
                                            </div>
                                        </InlineStack>
                                    </Box>
                                ))
                            )}
                        </BlockStack>
                    </Card>
                </Layout.Section>
            </Layout>
        </Page>
    );
}
