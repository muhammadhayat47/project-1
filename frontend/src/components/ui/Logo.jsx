export default function Logo({ size = 36, className = "" }) {
  return (
    <img
      src="/logo.svg"
      width={size}
      height={size}
      alt="CareerNova AI logo"
      className={className}
      style={{ width: size, height: size }}
    />
  );
}
