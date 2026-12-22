"use client";

import { type ReactNode, useState, useSyncExternalStore } from "react";
import Image from "next/image";
import { Button } from "@astryxdesign/core/Button";
import { Icon } from "@astryxdesign/core/Icon";
import { IconButton } from "@astryxdesign/core/IconButton";
import { Popover } from "@astryxdesign/core/Popover";
import { HStack, Stack } from "@astryxdesign/core/Stack";
import { Text } from "@astryxdesign/core/Text";
import {
  CopyIcon,
  EnvelopeSimpleIcon,
  PaperPlaneTiltIcon,
  WechatLogoIcon,
} from "@phosphor-icons/react";
import type { Locale } from "../locale";

const address = "xinhuawinshare@foxmail.com";
const mailto = `mailto:${address}`;
const wechat = "/contact/wechat.png";

function EmailPopover({
  label,
  zh,
  children,
}: {
  label: string;
  zh: boolean;
  children: ReactNode;
}) {
  const copyLabel = zh ? "复制邮箱" : "Copy email";
  const [feedback, setFeedback] = useState("");
  async function copy() {
    try {
      await navigator.clipboard.writeText(address);
      setFeedback(zh ? "邮箱地址已复制" : "Email address copied");
    } catch {
      setFeedback(
        zh
          ? "请选中上方邮箱地址手动复制"
          : "Select the address above to copy it manually.",
      );
    }
  }

  return (
    <Popover
      placement="above"
      label={label}
      onOpenChange={() => setFeedback("")}
      content={
        <Stack className="contact-panel" gap={2}>
          <Text type="supporting" color="secondary">
            {zh ? "联系邮箱" : "Email address"}
          </Text>
          <HStack gap={1} vAlign="center">
            <Text className="contact-address" type="code">
              {address}
            </Text>
            <IconButton
              variant="ghost"
              label={copyLabel}
              tooltip={copyLabel}
              icon={<Icon icon={CopyIcon} />}
              onClick={copy}
            />
          </HStack>
          <Button
            variant="primary"
            href={mailto}
            label={zh ? "发送邮件" : "Send email"}
            icon={<Icon icon={PaperPlaneTiltIcon} />}
          />
          <Text type="supporting" role="status">
            {feedback}
          </Text>
        </Stack>
      }
    >
      {children}
    </Popover>
  );
}

// Keep direct links usable in the static export before hydration.
const subscribe = () => () => {};
const client = () => true;
const server = () => false;

export function FooterContact({ locale }: { locale: Locale }) {
  const enhanced = useSyncExternalStore(subscribe, client, server);
  const zh = locale === "zh";
  const emailLabel = zh ? "邮箱" : "Email";
  const wechatLabel = zh ? "添加微信" : "Add on WeChat";
  const emailButton = (
    <IconButton
      className="contact-trigger"
      variant="ghost"
      size="lg"
      icon={<Icon icon={EnvelopeSimpleIcon} />}
      label={emailLabel}
      tooltip={emailLabel}
      href={enhanced ? undefined : mailto}
    />
  );
  const wechatButton = (
    <IconButton
      className="contact-trigger"
      variant="ghost"
      size="lg"
      icon={<Icon icon={WechatLogoIcon} />}
      label={wechatLabel}
      tooltip={wechatLabel}
      href={enhanced ? undefined : wechat}
    />
  );

  return (
    <HStack className="footer-contact" vAlign="center" gap={0}>
      <span>{zh ? "联系我们" : "Contact us"}</span>
      {enhanced
        ? (
          <EmailPopover label={emailLabel} zh={zh}>
            {emailButton}
          </EmailPopover>
        )
        : emailButton}
      {enhanced
        ? (
          <Popover
            placement="above"
            label={wechatLabel}
            content={
              <Stack className="contact-panel" gap={2}>
                <Image
                  unoptimized
                  width={208}
                  height={208}
                  src="/contact/wechat.svg"
                  alt={zh ? "微信联系二维码" : "WeChat contact QR code"}
                />
                <Button
                  variant="secondary"
                  href={wechat}
                  target="_blank"
                  rel="noopener noreferrer"
                  label={zh ? "打开高清二维码" : "Open high-resolution QR"}
                />
              </Stack>
            }
          >
            {wechatButton}
          </Popover>
        )
        : wechatButton}
    </HStack>
  );
}
