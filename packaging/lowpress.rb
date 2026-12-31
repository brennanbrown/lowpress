class Lowpress < Formula
  include Language::Python::Virtualenv

  desc "One markdown folder, two protocols: static site generator for web and gemini"
  homepage "https://github.com/brennanbrown/lowpress"
  url "https://files.pythonhosted.org/packages/34/66/034b7004c277a60e371b6825424820a7538799d79b32409cd3df3c35d048/lowpress-0.2.2.tar.gz"
  sha256 "5e3cdefa1c8fa79d2ff80ae56929836966130f9febadb9cf0b9ccc251138e4df"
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
