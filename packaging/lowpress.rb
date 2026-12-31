class Lowpress < Formula
  include Language::Python::Virtualenv

  desc "One markdown folder, two protocols: static site generator for web and gemini"
  homepage "https://github.com/brennanbrown/lowpress"
  url "https://files.pythonhosted.org/packages/48/c1/b29a5bbdcd55b326b1d8cb5d057d808dd1020fc01b66e9b64a7d7dcdc8a0/lowpress-0.2.0.tar.gz"
  sha256 "7786b4c0bb0a7ddd27653af24486602a9cea53da786dde7dc6a1d0a58a723247"
  license "AGPL-3.0-or-later"

  depends_on "lowdown"
  depends_on "python@3.13"

  resource "pyyaml" do
    url "https://files.pythonhosted.org/packages/e8/84/61687654a726c5a28b92f74c70745ee9bf769167e0222135399fe183abbe/pyyaml-6.0.5.tar.gz"
    sha256 "0a4ff1cc504d5eb9d6b29df2b701379809d9a98a6d30c09a0ae135feb9b3b5f4"
  end

  def install
    virtualenv_install_with_resources
  end

  test do
    system bin/"lowpress", "new", "t", "-y"
    cd "t" do
      system bin/"lowpress"
    end
    assert_predicate testpath/"t/out/www/index.html", :exist?
    assert_predicate testpath/"t/out/gemini/index.gmi", :exist?
  end
end
